from __future__ import annotations

import os
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import List, Dict, Optional

import requests
from cachetools import TTLCache

from finnie.utils.logger import log

SERP_ENDPOINT = "https://serpapi.com/search.json"

# Cache: key = (query, num), value = results list
# TTL = 45 minutes (adjust)
_news_cache = TTLCache(maxsize=256, ttl=45 * 60)


def _utcnow_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _get_api_key() -> Optional[str]:
    return os.getenv("SERPAPI_API_KEY")


def serp_news_search(query: str, *, num: int = 8, gl: str = "us", hl: str = "en") -> List[Dict[str, str]]:
    """
    Fetch Google News results via SerpAPI.
    Returns a normalized list of dicts: title/url/source/published/snippet.
    Cached with TTL.
    """
    api_key = _get_api_key()
    if not api_key:
        log.info("[news] SERPAPI_API_KEY not set; returning empty results.")
        return []

    cache_key = (query.strip().lower(), int(num))
    if cache_key in _news_cache:
        log.debug(f"[news] Cache hit for query={query}")
        return _news_cache[cache_key]

    params = {
        "engine": "google",
        "q": query,
        "tbm": "nws",          # news vertical
        "num": min(num, 10),
        "gl": gl,
        "hl": hl,
        "api_key": api_key,
    }

    last_err = None
    for attempt in range(3):
        try:
            t0 = time.perf_counter()
            r = requests.get(SERP_ENDPOINT, params=params, timeout=20)
            r.raise_for_status()
            data = r.json()
            raw = data.get("news_results", []) or []

            out: List[Dict[str, str]] = []
            for item in raw[:num]:
                out.append({
                    "title": item.get("title", ""),
                    "url": item.get("link", ""),
                    "source": item.get("source", ""),
                    "published": item.get("date", ""),   # may be relative like "2 hours ago"
                    "snippet": item.get("snippet", "") or item.get("summary", ""),
                    "query": query,
                    "fetched_at": _utcnow_iso(),
                })

            _news_cache[cache_key] = out
            log.info(f"[news] SERP fetched {len(out)} items in {time.perf_counter()-t0:.2f}s for query={query}")
            return out

        except Exception as e:
            last_err = e
            log.warning(f"[news] SERP attempt {attempt+1} failed: {e}")
            time.sleep(1.2 * (attempt + 1))

    log.error(f"[news] SERP failed after retries for query={query}. Last error: {last_err}")
    return []
