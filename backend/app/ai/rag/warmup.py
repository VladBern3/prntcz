"""Knowledge start-up in the background: the API serves while the model loads and Qdrant syncs.

Before M8 the container ran the knowledge sync before uvicorn, so the API was unreachable for the
first minute (or several, on the first start that downloads the model). Now the sync runs in a
thread. Meanwhile the chat answers without knowledge (the prompt's "unavailable" path) and
`/health/ready` reports `knowledge: starting`.
"""

import logging
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from app.ai.rag.documents import load_directory
from app.ai.rag.embeddings import get_embedder
from app.ai.rag.ingest import sync
from app.ai.rag.store import get_store
from app.core.config import get_settings

log = logging.getLogger(__name__)

Status = Literal["off", "starting", "ok", "failed"]


@dataclass
class KnowledgeState:
    status: Status = "off"  # "off": no warm-up in this process (tests, CLI)


STATE = KnowledgeState()


def run(sync_knowledge: bool) -> None:
    STATE.status = "starting"
    try:
        embedder = get_embedder()  # first start downloads the model (~1.2 GB)
        if sync_knowledge:
            chunks = load_directory(Path(get_settings().knowledge_dir))
            if not chunks:  # a missing mount must not wipe the index
                raise RuntimeError("no knowledge documents found; index left unchanged")
            report = sync(chunks, get_store(), embedder)
            log.info("knowledge sync: %s", report)
        STATE.status = "ok"
    except Exception:
        log.exception("knowledge start-up failed; chat runs without knowledge")
        STATE.status = "failed"


def start(sync_knowledge: bool) -> threading.Thread:
    thread = threading.Thread(
        target=run, args=(sync_knowledge,), name="knowledge-warmup", daemon=True
    )
    thread.start()
    return thread
