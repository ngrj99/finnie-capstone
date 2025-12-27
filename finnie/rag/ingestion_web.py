from __future__ import annotations
from typing import List, Dict, Optional
from time import perf_counter
from langchain_text_splitters import RecursiveCharacterTextSplitter
from finnie.rag.vector_store import init_chroma, nuke_chroma, DEFAULT_DIR
from finnie.rag.web_ingestion import harvest_documents
from finnie.utils.logger import log

def build_web_index(sources_yaml: str, persist_dir: Optional[str] = None, 
                    chunk_size: int = 900, chunk_overlap: int = 120) -> int:
    """
    Crawl + index external education sources into Chroma (finance_kb).
    """
    t0 = perf_counter()
    docs: List[Dict] = harvest_documents(sources_yaml)
    if not docs:
        log.warning("[web-ingest] No documents harvested.")
        return 0

    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)

    texts, metas = [], []
    for d in docs:
        chunks = splitter.split_text(d["text"])
        for ch in chunks:
            texts.append(ch)
            metas.append({
                "title": d["title"],
                "url": d["url"],
                "domain": d["domain"],
                "published_at": d.get("published_at") or "",
                "harvested_at": d["harvested_at"],
                "source": "web",
            })

    vs = init_chroma(str(persist_dir or DEFAULT_DIR))
    vs.add_texts(texts=texts, metadatas=metas)
    log.info(f"[web-ingest] Indexed chunks: {len(texts)} in {perf_counter()-t0:.2f}s")
    return len(texts)
