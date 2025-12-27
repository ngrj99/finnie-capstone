from typing import Optional
from .vector_store import init_chroma, DEFAULT_DIR

def retrieve(query: str, k: int = 3, persist_dir: Optional[str] = None):
    vs = init_chroma(persist_dir or str(DEFAULT_DIR))
    return vs.similarity_search(query, k=k)
