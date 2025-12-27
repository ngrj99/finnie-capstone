from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional
from time import perf_counter

from finnie.data_sources.yfinance_client import get_history
from finnie.orchestration.llm_utils import ask_llm

from finnie.data_sources.news_client import serp_news_search
from finnie.orchestration.news_summarizer import summarize_headlines

# ---- logging (use project logger if available; else set up a local fallback) ----
try:
    from finnie.utils.logger import log  # expects %(asctime)s | %(levelname)s | %(name)s | %(message)s
except Exception:
    import logging
    log = logging.getLogger("finnie.agents.market_agent")
    if not log.handlers:
        _h = logging.StreamHandler()
        _fmt = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        _h.setFormatter(_fmt)
        log.addHandler(_h)
        log.setLevel(logging.INFO)


@dataclass
class AgentResponse:
    role: str
    content: str
    citations: List[Dict[str, str]]


class MarketAnalystAgent:
    name = "MarketAnalystAgent"
    system = (
        "You analyze market data concisely. Summarize prices and 30-day changes clearly, "
        "avoid sensational language, and include a clear 'not financial advice' note."
    )

    # ---------- ticker parsing ----------
    def _extract_symbols(self, text: str) -> List[str]:
        """
        1) $-prefixed tickers like $AAPL, $MSFT (1–5 letters)
        2) Already-uppercase tokens 2–5 chars (AAPL, MSFT, SPY) in the ORIGINAL text
        3) De-dupe, keep order, cap at 5
        """
        candidates: List[str] = []

        for m in re.findall(r"\$([A-Za-z]{1,5})\b", text):
            candidates.append(m.upper())

        for m in re.findall(r"\b([A-Z]{2,5})\b", text):
            candidates.append(m)

        seen, out = set(), []
        for s in candidates:
            if s not in seen:
                seen.add(s)
                out.append(s)

        final = out[:5] or ["SPY"]
        log.debug(f"[{self.name}] Extracted symbols: {final}")
        return final

    # ---------- computation ----------
    def _thirty_day_stats(self, symbol: str) -> Optional[Dict[str, float]]:
        """
        Returns {'last': float, 'change30': float} or None if insufficient data.
        """
        t0 = perf_counter()
        try:
            df = get_history(symbol, days=30)
        except Exception as e:
            log.exception(f"[{self.name}] get_history failed for {symbol}: {e}")
            return None
        finally:
            log.debug(f"[{self.name}] get_history({symbol}) in {perf_counter() - t0:.2f}s")

        if df.empty or "Close" not in df.columns or len(df) < 2:
            log.warning(f"[{self.name}] No/insufficient data for {symbol}.")
            return None

        try:
            last_close = float(df["Close"].iloc[-1])
            first_close = float(df["Close"].iloc[0])
            change = (last_close / first_close - 1.0) * 100.0
            return {"last": last_close, "change30": change}
        except Exception as e:
            log.exception(f"[{self.name}] Failed computing stats for {symbol}: {e}")
            return None

    # ---------- main handler ----------
    def handle(self, message: str, context: Dict[str, Any] | None = None) -> AgentResponse:
        start = perf_counter()
        log.info(f"[{self.name}] Handling message: {message}")

        symbols = self._extract_symbols(message)
        if not symbols:
            log.warning(f"[{self.name}] No symbols extracted; defaulting to SPY.")
            symbols = ["SPY"]

        bullets: List[str] = []
        citations: List[Dict[str, str]] = []

        for sym in symbols:
            log.info(f"[{self.name}] Fetching 30-day stats for {sym} ...")
            stats = self._thirty_day_stats(sym)

            if not stats:
                bullets.append(f"**{sym}** — data unavailable.")
                continue

            bullets.append(
                f"**{sym}** — Last: {stats['last']:.2f} USD | 30-day: {stats['change30']:.2f}% | Source: history"
            )
            citations.append({
                "title": f"{sym} price",
                "snippet": "Computed from recent daily closes",
                "source": "stooq/yahoo history",
            })

            # ---- SERP news (optional live layer) ----
            news = serp_news_search(f"{sym} stock", num=6)
            if news:
                bullets.append(f"**{sym} — Recent news themes:**")
                bullets.append(summarize_headlines(sym, news))

                for it in news[:4]:
                    citations.append({
                        "title": f"{sym} news: {it.get('title', '')[:80]}",
                        "snippet": f"{it.get('source', '')} • {it.get('published', '')}",
                        "url": it.get("url", ""),
                        "source": "serpapi.google_news",
                    })

        draft = "\n".join(f"- {b}" for b in bullets) + "\n\nNote: This is informational, not financial advice."
        log.debug(f"[{self.name}] Draft before polish:\n{draft}")

        t_llm0 = perf_counter()
        try:
            polished = ask_llm(
                f"Polish these bullet points for a user:\n\n{draft}",
                system=self.system,
            )
            log.info(f"[{self.name}] LLM polish completed in {perf_counter() - t_llm0:.2f}s")
        except Exception as e:
            log.exception(f"[{self.name}] LLM polish failed; returning draft. Error: {e}")
            polished = draft

        elapsed = perf_counter() - start
        log.info(f"[{self.name}] Completed. Symbols={symbols} | bullets={len(bullets)} | t={elapsed:.2f}s")

        return AgentResponse(self.name, polished, citations)
