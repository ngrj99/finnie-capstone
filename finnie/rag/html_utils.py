from __future__ import annotations
import trafilatura

def extract_readable(url: str, html: str | None = None) -> dict | None:
    """
    Returns {'title','text','date'} using trafilatura; None if failed.
    """
    try:
        if html is None:
            downloaded = trafilatura.fetch_url(url, no_ssl=True, timeout=20)
        else:
            downloaded = html
        if not downloaded:
            return None
        data = trafilatura.extract(downloaded, include_comments=False, include_tables=False, 
                                   include_formatting=True, output="json")
        if not data:
            return None
        import json
        obj = json.loads(data)
        text = (obj.get("text") or "").strip()
        if not text:
            return None
        return {
            "title": (obj.get("title") or url).strip(),
            "text": text,
            "date": obj.get("date") or obj.get("published") or obj.get("modified"),
        }
    except Exception:
        return None
