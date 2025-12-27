from typing import List, Dict, Optional
from time import perf_counter
from langchain_text_splitters import RecursiveCharacterTextSplitter
from .vector_store import init_chroma, nuke_chroma, DEFAULT_DIR
from finnie.utils.logger import log

SEED_CORPUS: List[Dict[str, str]] = [
    {"title": "Risk vs Return",
     "text": "Higher expected returns usually come with higher risk. Diversification reduces unsystematic risk by spreading across assets."},
    {"title": "Index Funds",
     "text": "Low-cost index funds track a market index and often outperform high-fee active funds over the long term."},
    {"title": "Dollar-Cost Averaging",
     "text": "Invest a fixed amount at regular intervals to reduce timing risk and smooth volatility."},
    {"title": "Emergency Fund",
     "text": "Keep 3-6 months of expenses in liquid, low-risk accounts before investing aggressively."},
    {"title": "Asset Allocation",
     "text": "Your mix of stocks, bonds, and cash should reflect goals, horizon, and risk tolerance. Rebalance periodically."},
]

def build_or_refresh_index(persist_dir: Optional[str] = None) -> int:
    t0 = perf_counter()
    final_dir = persist_dir or str(DEFAULT_DIR)
    log.info(f"[RAG] Rebuilding index at {final_dir}")

    splitter = RecursiveCharacterTextSplitter(chunk_size=400, chunk_overlap=40)

    texts, metas = [], []
    for doc in SEED_CORPUS:
        for chunk in splitter.split_text(doc["text"]):
            texts.append(chunk)
            metas.append({"title": doc["title"]})

    nuke_chroma(final_dir)
    vs = init_chroma(final_dir)

    try:
        vs.add_texts(texts=texts, metadatas=metas)
        log.info(f"[RAG] Indexed chunks: {len(texts)} in {perf_counter()-t0:.2f}s")
        return len(texts)
    except Exception as e:
        log.warning(f"[RAG] First add_texts failed, retrying clean. Error: {e}")
        nuke_chroma(final_dir)
        vs = init_chroma(final_dir)
        vs.add_texts(texts=texts, metadatas=metas)
        log.info(f"[RAG] Indexed chunks (second try): {len(texts)} in {perf_counter()-t0:.2f}s")
        return len(texts)
