from __future__ import annotations
import re
from dataclasses import dataclass
from typing import Optional, Tuple
from typing import Optional, List, Dict

from finnie.agents.education_agent import EducatorAgent
from finnie.agents.market_agent import MarketAnalystAgent
from finnie.agents.compliance_agent import ComplianceGuardAgent
from finnie.utils.logger import log
from time import perf_counter

# lightweight symbol detector (same logic spirit as MarketAnalystAgent, but local)
_TICKER_DOLLAR = re.compile(r"\$([A-Za-z]{1,5})\b")
_TICKER_UPPER  = re.compile(r"\b([A-Z]{2,5})\b")

_MARKET_KEYWORDS = {
    "stock", "stocks", "ticker", "price", "market", "quote", "trend",
    "pe ratio", "earnings", "dividend", "portfolio", "nasdaq", "dow", "s&p",
}

@dataclass
class RouteResult:
    agent_name: str
    output: str
    routed_on: str  # "symbols" | "keywords" | "default"
    citations: Optional[List[Dict[str, str]]] = None

class Router:
    def __init__(self) -> None:
        self.educator = EducatorAgent()
        self.market   = MarketAnalystAgent()
        self.guard    = ComplianceGuardAgent()
        log.info("[Router] Initialized with Educator, Market, Compliance agents.")

    def _extract_symbols(self, text: str) -> list[str]:
        cands = []
        cands += [m.upper() for m in _TICKER_DOLLAR.findall(text)]
        cands += _TICKER_UPPER.findall(text)  # already-uppercase tokens only
        # de-dupe keep order
        seen, out = set(), []
        for s in cands:
            if s not in seen:
                seen.add(s)
                out.append(s)
        log.debug(f"[Router] Extracted symbols: {out[:5]}")
        return out[:5]

    def _has_market_keywords(self, text: str) -> bool:
        t = text.lower()
        hit = any(k in t for k in _MARKET_KEYWORDS)
        log.debug(f"[Router] Market keywords present: {hit}")
        return hit

    def route(self, user_message: str) -> RouteResult:
        t0 = perf_counter()
        log.info(f"[Router] Received message: {user_message}")
        symbols = self._extract_symbols(user_message)

        if symbols or self._has_market_keywords(user_message):
            log.info(f"[Router] Routing → MarketAnalystAgent (reason: {'symbols' if symbols else 'keywords'})")
            res = self.market.handle(user_message)
            guarded = self.guard.review(res.content)
            dt = perf_counter() - t0
            log.info(f"[Router] Completed via MarketAnalystAgent in {dt:.2f}s")
            return RouteResult(agent_name=self.market.name, output=guarded.content, routed_on="symbols" if symbols else "keywords", citations=res.citations)

        log.info("[Router] Routing → EducatorAgent (reason: default)")
        res = self.educator.handle(user_message)
        guarded = self.guard.review(res.content)
        dt = perf_counter() - t0
        log.info(f"[Router] Completed via EducatorAgent in {dt:.2f}s")
        return RouteResult(agent_name=self.educator.name, output=guarded.content, routed_on="default", citations=res.citations)
