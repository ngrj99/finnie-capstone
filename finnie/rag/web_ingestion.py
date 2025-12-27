from __future__ import annotations
import os, re, time, json, yaml, feedparser, requests
from typing import List, Dict
from datetime import datetime, timezone
from urllib.parse import urlparse
from finnie.rag.html_utils import extract_readable
from finnie.utils.logger import log

HEADERS = {"User-Agent": "FinnieEduBot/1.0 (+local educational use)"}

def _safe_get(url: str, timeout: int = 20) -> str | None:
    try:
        r = requests.get(url, headers=HEADERS, timeout=timeout)
        if r.ok and r.text:
            return r.text
    except Exception as e:
        log.debug(f"[web] GET error for {url}: {e}")
    return None

def _parse_rss(feed_url: str) -> List[Dict]:
    out: List[Dict] = []
    try:
        f = feedparser.parse(feed_url)
        for e in f.entries[:50]:
            url = e.get("link")
            if not url: 
                continue
            out.append({
                "url": url,
                "title": e.get("title"),
                "published": e.get("published") or e.get("updated"),
            })
    except Exception as e:
        log.debug(f"[web] RSS error {feed_url}: {e}")
    return out

def load_sources(yaml_path: str) -> Dict[str, List[str]]:
    with open(yaml_path, "r") as fh:
        data = yaml.safe_load(fh) or {}
    return {"rss": data.get("rss", []), "urls": data.get("urls", [])}

def crawl_sources(yaml_path: str) -> List[Dict]:
    cfg = load_sources(yaml_path)
    candidates: List[Dict] = []

    # RSS feeds → article URLs
    for feed in cfg["rss"]:
        log.info(f"[web] RSS: {feed}")
        candidates.extend(_parse_rss(feed))

    # static URLs
    for u in cfg["urls"]:
        candidates.append({"url": u})

    # de-dupe by url
    seen, uniq = set(), []
    for c in candidates:
        u = c["url"]
        if u not in seen:
            seen.add(u)
            uniq.append(c)
    log.info(f"[web] Unique candidates: {len(uniq)}")
    return uniq

def harvest_documents(yaml_path: str) -> List[Dict]:
    docs: List[Dict] = []
    for c in crawl_sources(yaml_path):
        url = c["url"]
        html = _safe_get(url)
        if not html:
            continue
        article = extract_readable(url, html)
        if not article:
            continue
        text = article["text"]
        # light sanity filter: skip tiny pages
        if len(text.split()) < 150:
            continue
        doc = {
            "title": article["title"] or c.get("title") or url,
            "text": text,
            "url": url,
            "published_at": c.get("published") or article.get("date"),
            "domain": urlparse(url).netloc,
            "harvested_at": datetime.now(timezone.utc).isoformat(),
        }
        docs.append(doc)
        log.info(f"[web] + {doc['title']}  ({doc['domain']})")
        time.sleep(0.4)  # be polite
    log.info(f"[web] harvested docs: {len(docs)}")
    return docs
