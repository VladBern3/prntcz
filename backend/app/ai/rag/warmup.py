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

from sqlalchemy.orm import Session

from app.ai.rag.embeddings import get_embedder
from app.core.config import get_settings
from app.db import get_engine

log = logging.getLogger(__name__)

Status = Literal["off", "starting", "ok", "failed"]


@dataclass
class KnowledgeState:
    status: Status = "off"  # "off": no warm-up in this process (tests, CLI)


STATE = KnowledgeState()


def run(sync_knowledge: bool) -> None:
    STATE.status = "starting"
    try:
        get_embedder()  # first start downloads the model (~1.2 GB)
        if sync_knowledge:
            log.info("knowledge sync: %s", sync_from_db())
        STATE.status = "ok"
    except Exception:
        log.exception("knowledge start-up failed; chat runs without knowledge")
        STATE.status = "failed"


def sync_from_db(import_files: bool = False) -> str:
    """Index the published documents (M13: the database is the source of truth). An empty table
    is seeded from knowledge/*.md first."""
    from app.services import knowledge  # app.services imports app.ai: keep the import lazy

    with Session(get_engine()) as db:
        if import_files or knowledge.count_documents(db) == 0:
            added = knowledge.import_directory(db, Path(get_settings().knowledge_dir))
            log.info("knowledge: imported %s", added or "nothing new")
        if not knowledge.published_chunks(db):  # a missing seed must not wipe the index
            raise RuntimeError("no published knowledge documents; index left unchanged")
        return str(knowledge.sync_index(db))


def start(sync_knowledge: bool) -> threading.Thread:
    thread = threading.Thread(
        target=run, args=(sync_knowledge,), name="knowledge-warmup", daemon=True
    )
    thread.start()
    return thread
