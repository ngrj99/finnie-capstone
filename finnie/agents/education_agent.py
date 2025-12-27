from __future__ import annotations

from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from time import perf_counter
from datetime import datetime

from finnie.rag.retriever import retrieve
from finnie.orchestration.llm_utils import ask_llm
from finnie.utils.logger import log

# SERP news client + summarizer (from the Step 3 design)
from finnie.data_sources.news_client import serp_news_search


@dataclass
class AgentResponse:
    role: str
    content: str
    citations: List[Dict[str, str]]


class EducatorAgent:
    name = "EducatorAgent"
    system = (
        "You are a neutral, helpful financial-literacy educator. "
        "Explain concepts clearly, avoid hype, do not give investment advice. "
        "Use the provided knowledge snippets as the main factual base. "
        "If optional news/articles are provided, use them only as examples and do not "
        "assume facts beyond what headlines/snippets explicitly say. "
        "If unsure, say so briefly."
    )

    def __init__(self, use_serp_by_default: bool = False) -> None:
        """
        use_serp_by_default:
          - False: only call SERP when user query clearly asks for recent/current items
          - True: always call SERP as a supplement (costs more)
        """
        self.use_serp_by_default = use_serp_by_default

    # ---------- helpers ----------
    @staticmethod
    def _fmt_date(d: str) -> str:
        """Best-effort date shortener."""
        if not d:
            return "n/a"
        # many SERP dates are relative strings, keep as-is
        if "ago" in d.lower() or "yesterday" in d.lower() or "today" in d.lower():
            return d
        # try parse a couple common patterns; otherwise truncate
        for fmt in ("%Y-%m-%d", "%Y/%m/%d"):
            try:
                return datetime.strptime(d, fmt).strftime("%Y-%m-%d")
            except Exception:
                pass
        return d[:25]

    @staticmethod
    def _wants_current(message: str) -> bool:
        """
        Heuristic: when user asks 'latest/today/news/why did market drop' etc.
        """
        m = message.lower()
        triggers = [
            "news", "latest", "today", "this week", "recent", "headline",
            "what happened", "why did", "market drop", "market crash",
            "fed", "inflation report", "earnings", "rate cut", "rate hike"
        ]
        return any(t in m for t in triggers)

    # ---------- main ----------
    def handle(self, message: str, context: Dict[str, Any] | None = None) -> AgentResponse:
        t0 = perf_counter()
        log.info(f"[{self.name}] Handling: {message}")

        # ---- 1) RAG retrieve (primary) ----
        hits = retrieve(message, k=3)
        log.info(f"[{self.name}] RAG hits: {len(hits)}")

        kb_blocks: List[str] = []
        kb_cites: List[Dict[str, str]] = []

        for i, h in enumerate(hits, 1):
            md = h.metadata or {}
            title = md.get("title", "Untitled")
            domain = md.get("domain", "")
            pub = md.get("published_at", "")
            pub_s = self._fmt_date(pub) if pub else "n/a"
            header = f"{title}"
            extra = []
            if domain:
                extra.append(domain)
            if pub and pub_s != "n/a":
                extra.append(pub_s)
            if extra:
                header += f" ({', '.join(extra)})"

            kb_blocks.append(f"[KB{i}] {header}: {h.page_content.strip()}")

            kb_cites.append({
                "title": title,
                "snippet": (h.page_content[:160] + "...") if len(h.page_content) > 160 else h.page_content,
                "url": md.get("url", ""),
                "domain": domain,
                "published_at": pub_s,
                "source": md.get("source", "kb"),
            })

        kb_snippets = "\n\n".join(kb_blocks) if kb_blocks else "(No KB snippets available.)"

        # ---- 2) SERP supplement (optional) ----
        use_serp = self.use_serp_by_default or self._wants_current(message)

        serp_items: List[Dict[str, str]] = []
        serp_block = ""
        serp_cites: List[Dict[str, str]] = []

        if use_serp:
            t_serp0 = perf_counter()
            serp_items = serp_news_search(message, num=5)
            log.info(f"[{self.name}] SERP items: {len(serp_items)} in {perf_counter() - t_serp0:.2f}s")

            if serp_items:
                lines = []
                for j, it in enumerate(serp_items[:5], 1):
                    title = it.get("title", "")
                    src = it.get("source", "")
                    date = self._fmt_date(it.get("published", ""))
                    lines.append(f"[NEWS{j}] {title} ({src}, {date})")

                    serp_cites.append({
                        "title": title,
                        "snippet": f"{src} • {date}",
                        "url": it.get("url", ""),
                        "source": "serpapi.google_news",
                    })

                serp_block = (
                    "\n\nOptional current articles/headlines (use as examples only; "
                    "do not assume facts beyond what is written):\n"
                    + "\n".join(lines)
                )
            else:
                serp_block = "\n\n(Optional current headlines: none found.)"

        # ---- 3) Compose the LLM prompt ----
        prompt = f"""User question: {message}

Primary knowledge base snippets (use for factual explanation):
{kb_snippets}
{serp_block}

Write a concise, friendly answer.
- Use KB snippets for definitions, principles, and factual explanations.
- If NEWS items are present, you may mention them only as examples of what outlets are discussing.
- Do not provide investment advice.
- If the question requires specific up-to-the-minute facts and NEWS is empty, say so briefly.
"""

        # ---- 4) Ask LLM ----
        t_llm0 = perf_counter()
        reply = ask_llm(prompt, system=self.system)
        log.info(f"[{self.name}] LLM completed in {perf_counter() - t_llm0:.2f}s")

        # ---- 5) Merge citations ----
        citations = kb_cites + serp_cites
        log.info(f"[{self.name}] Completed in {perf_counter() - t0:.2f}s | citations={len(citations)}")

        return AgentResponse(self.name, reply, citations)
