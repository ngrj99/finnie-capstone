import wikipedia

def quick_define(term: str, sentences: int = 2) -> str | None:
    try:
        return wikipedia.summary(term, sentences=sentences, auto_suggest=True, redirect=True)
    except Exception:
        return None
