import pytest
from finnie.rag.ingestion import build_or_refresh_index
from finnie.rag.retriever import retrieve

@pytest.mark.unit
def test_rag_build_and_retrieve(tmp_path):
    # Build index into a temp directory (never use user_data_dir in tests)
    n = build_or_refresh_index(persist_dir=str(tmp_path))
    assert n > 0

    hits = retrieve("diversification", k=2, persist_dir=str(tmp_path))
    assert len(hits) > 0
    assert hasattr(hits[0], "page_content")
