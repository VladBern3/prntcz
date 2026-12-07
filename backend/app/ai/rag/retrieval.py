"""Retrieve knowledge for a question and render it for the model.

Retrieved text is untrusted data: it is wrapped in a delimited block, escaped so it cannot close
that block, and the system prompt tells the model to treat it as reference material only.
"""

import html
import logging
import time
from dataclasses import dataclass, field
from typing import Literal

from app.ai.rag.embeddings import Embedder, embedder_loaded, get_embedder
from app.ai.rag.store import KnowledgeStore, get_store
from app.core.config import get_settings

log = logging.getLogger(__name__)
MAX_QUERY_CHARS = 1000


@dataclass(frozen=True)
class Hit:
    chunk_id: str
    doc_id: str
    title: str
    section: str
    question: str
    answer: str
    status: str
    score: float

    @property
    def source(self) -> dict:
        """What the UI shows as a citation (no answer text)."""
        return {"id": self.chunk_id, "title": self.title, "question": self.question}


@dataclass
class Retrieval:
    status: Literal["ok", "unavailable"] = "ok"
    hits: list[Hit] = field(default_factory=list)
    best_score: float | None = None
    latency_ms: int = 0


def retrieve(
    question: str,
    store: KnowledgeStore | None = None,
    embedder: Embedder | None = None,
    wait_for_model: bool = True,
) -> Retrieval:
    """`wait_for_model=False` (chat): while the model is still loading after a start, answer
    without knowledge instead of making the customer wait (CLI tools wait)."""
    s = get_settings()
    started = time.perf_counter()
    if embedder is None and not wait_for_model and not embedder_loaded():
        log.info("embedding model still loading; answering without knowledge")
        return Retrieval(status="unavailable", latency_ms=_ms(started))
    try:
        store = store or get_store()
        embedder = embedder or get_embedder()
        scored = store.search(embedder.embed_query(question[:MAX_QUERY_CHARS]), s.rag_top_k)
    except Exception:
        # Qdrant down, collection missing, model unavailable: chat continues without knowledge.
        log.exception("knowledge retrieval failed")
        return Retrieval(status="unavailable", latency_ms=_ms(started))
    hits = [
        Hit(
            chunk_id=p["chunk_id"],
            doc_id=p["doc_id"],
            title=p["title"],
            section=p["section"],
            question=p["question"],
            answer=p["answer"],
            status=p.get("status", ""),
            score=round(score, 4),
        )
        for score, p in scored
        if score >= s.rag_min_score
    ]
    best = round(scored[0][0], 4) if scored else None
    return Retrieval(hits=hits, best_score=best, latency_ms=_ms(started))


def _ms(started: float) -> int:
    return int((time.perf_counter() - started) * 1000)


def render_context(r: Retrieval) -> str:
    """Knowledge block prepended to the customer's latest message."""
    if r.status == "unavailable":
        return '<knowledge_base status="unavailable"></knowledge_base>'
    if not r.hits:
        return '<knowledge_base status="no_match"></knowledge_base>'
    parts = ['<knowledge_base status="ok">']
    for h in r.hits:
        parts.append(
            f'<document id="{_esc(h.chunk_id)}" title="{_esc(h.title)}" '
            f'status="{_esc(h.status)}">\n'
            f"Q: {_esc(h.question)}\nA: {_esc(h.answer)}\n</document>"
        )
    parts.append("</knowledge_base>")
    return "\n".join(parts)


def _esc(text: str) -> str:
    return html.escape(text, quote=True)
