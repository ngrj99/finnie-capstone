import os
from pathlib import Path
from typing import Optional
from platformdirs import user_data_dir
from langchain_openai import OpenAIEmbeddings
from finnie.utils.logger import log
try:
    from langchain_chroma import Chroma
except ModuleNotFoundError:
    Chroma = None

APP_NAME = "Finnie"
APP_AUTHOR = "Finnie"

DEFAULT_DIR = Path(user_data_dir(APP_NAME, APP_AUTHOR)) / "chroma"

def _ensure_writable_dir(path: Path):
    path.mkdir(parents=True, exist_ok=True)
    testfile = path / ".write_test"
    testfile.write_text("ok")
    testfile.unlink(missing_ok=True)

def get_embedder():
    log.debug("[RAG] Creating OpenAIEmbeddings (text-embedding-3-small)")
    return OpenAIEmbeddings(model="text-embedding-3-small")

def init_chroma(persist_dir: Optional[str] = None) -> Chroma:
    if Chroma is None:
        raise RuntimeError(
            "langchain-chroma is not installed. Install it with: pip install langchain-chroma"
        )

    dirpath = Path(persist_dir) if persist_dir else DEFAULT_DIR
    _ensure_writable_dir(dirpath)
    log.debug(f"[RAG] init_chroma at {dirpath}")
    return Chroma(
        collection_name="finance_kb",
        embedding_function=get_embedder(),
        persist_directory=str(dirpath),
    )

def nuke_chroma(persist_dir: Optional[str] = None):
    dirpath = Path(persist_dir) if persist_dir else DEFAULT_DIR
    import shutil
    if dirpath.exists():
        shutil.rmtree(dirpath, ignore_errors=True)
        log.info(f"[RAG] Cleared vector store at {dirpath}")
