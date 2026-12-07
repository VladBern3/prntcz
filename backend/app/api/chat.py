"""prnter chat API. Answers stream as Server-Sent Events over a POST response.

SSE events: `start`, `sources` {sources: [{id, title, question}]} (only when knowledge matched),
`delta` {text}, `tool` {name, ok} (a tool finished), `design_patch_proposed` {proposal_id,
design_id, expected_revision, document, changes} (applied only by the customer via PATCH
/designs), `done` {message_id, stop_reason, text}, `error` {code, retryable}.
`done.text` is authoritative (e.g. a refused partial answer is replaced).
"""

import json
import time
import uuid
from collections.abc import AsyncIterator, Callable, Generator
from datetime import datetime
from functools import lru_cache, partial
from typing import Annotated, Literal

import anyio
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field, field_validator

from app.ai.llm import LLM, AnthropicLLM, FakeLLM
from app.ai.rag.retrieval import Retrieval, retrieve
from app.ai.ratelimit import chat_limiter
from app.ai.tools.base import Toolset
from app.ai.tools.shop import SHOP_TOOLS
from app.api.deps import DB, CurrentPrincipal
from app.core.config import get_settings
from app.db import get_session_factory
from app.services import chat, designs

router = APIRouter(prefix="/chat", tags=["chat"])


@lru_cache
def _default_llm() -> LLM:
    s = get_settings()
    if s.llm_provider == "fake":
        if s.env == "production":
            raise RuntimeError("LLM_PROVIDER=fake is not allowed in production")
        return FakeLLM(reply=lambda text: ["[demo] ", "prnter (offline): ", text])
    return AnthropicLLM()


def get_llm() -> LLM:
    """Overridden in tests with FakeLLM."""
    return _default_llm()


def get_retriever() -> Callable[[str], Retrieval]:
    """Overridden in tests (no Qdrant, no embedding model)."""
    return partial(retrieve, wait_for_model=False)


def get_toolset() -> Toolset:
    """Overridden in tests to exercise the loop with scripted tools."""
    return SHOP_TOOLS


class ConversationOut(BaseModel):
    id: uuid.UUID


class SourceOut(BaseModel):
    id: str
    title: str
    question: str


class MessageOut(BaseModel):
    id: int
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime
    sources: list[SourceOut] = []
    proposals: list[dict] = []


class MessageIn(BaseModel):
    content: str = Field(min_length=1)
    design_id: uuid.UUID | None = None  # the design open in the designer, if any

    @field_validator("content")
    @classmethod
    def _clean(cls, v: str) -> str:
        # Drop control characters except newline/tab; they only serve to confuse.
        v = "".join(ch for ch in v if ch in "\n\t" or ch.isprintable()).strip()
        if not v:
            raise ValueError("empty")
        if len(v) > get_settings().chat_max_message_chars:
            raise ValueError("too_long")
        return v


@router.post("/sessions", response_model=ConversationOut, status_code=status.HTTP_201_CREATED)
def create_session(db: DB, principal: CurrentPrincipal) -> ConversationOut:
    conv = chat.create_conversation(db, principal)
    db.commit()
    return ConversationOut(id=conv.id)


@router.get("/sessions/{conv_id}/messages", response_model=list[MessageOut])
def get_messages(conv_id: uuid.UUID, db: DB, principal: CurrentPrincipal) -> list[MessageOut]:
    conv = chat.get_conversation(db, principal, conv_id)
    return [
        MessageOut(
            id=m.id,
            role=m.role,  # type: ignore[arg-type]
            content=m.content,
            created_at=m.created_at,
            sources=(m.meta or {}).get("sources", []),
            proposals=(m.meta or {}).get("proposals", []),
        )
        for m in chat.list_messages(db, conv)
        if m.content
    ]


def _rate_limit(request: Request, principal: CurrentPrincipal) -> None:
    s = get_settings()
    who = str(principal.user_id or principal.session_id)
    ip = request.client.host if request.client else "unknown"
    retry = chat_limiter.check(
        [
            (f"m:{who}", s.chat_rate_per_minute, 60),
            (f"d:{who}", s.chat_rate_per_day, 86400),
            (f"ip:{ip}", s.chat_ip_rate_per_minute, 60),
        ]
    )
    if retry is not None:
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS,
            {"code": "rate_limited"},
            headers={"Retry-After": str(int(retry) + 1)},
        )


_END = object()


def _close_when_idle(events: Generator, timeout_s: float = 120.0) -> None:
    """Close the turn generator; it may still be mid-`next()` in another worker thread."""
    deadline = time.monotonic() + timeout_s
    while True:
        try:
            events.close()  # runs run_turn's cleanup: stops the LLM stream, stores the outcome
            return
        except ValueError:  # "generator already executing"
            if time.monotonic() > deadline:
                return
            time.sleep(0.05)


async def _sse(events: Generator[chat.Event]) -> AsyncIterator[str]:
    """Drive the blocking turn in worker threads (it makes sync LLM and DB calls)."""
    while (e := await run_in_threadpool(next, events, _END)) is not _END:
        yield f"event: {e.type}\ndata: {json.dumps(e.data, ensure_ascii=False)}\n\n"


class TurnStream(StreamingResponse):
    """SSE response that always finalizes the turn, also when the client disconnects.

    On disconnect Starlette just abandons the body iterator; it would only be finalized by the
    garbage collector (upstream LLM stream left open, the partial answer never stored).
    """

    def __init__(self, events: Generator[chat.Event]) -> None:
        self._events = events
        super().__init__(
            _sse(events),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
        )

    async def __call__(self, scope, receive, send) -> None:  # type: ignore[no-untyped-def]
        try:
            await super().__call__(scope, receive, send)
        finally:
            with anyio.CancelScope(shield=True):
                await anyio.to_thread.run_sync(_close_when_idle, self._events)


@router.post("/sessions/{conv_id}/messages")
def post_message(
    conv_id: uuid.UUID,
    body: MessageIn,
    request: Request,
    db: DB,
    principal: CurrentPrincipal,
    llm: Annotated[LLM, Depends(get_llm)],
    session_factory: Annotated[object, Depends(get_session_factory)],
    retriever: Annotated[Callable[[str], Retrieval], Depends(get_retriever)],
    toolset: Annotated[Toolset, Depends(get_toolset)],
) -> StreamingResponse:
    conv = chat.get_conversation(db, principal, conv_id)  # 404 before spending rate budget
    if body.design_id is not None:
        designs.get_design(db, principal, body.design_id)  # someone else's design: 404
    _rate_limit(request, principal)
    try:
        chat.add_user_message(db, conv, body.content)
    except chat.ConversationFullError:
        raise HTTPException(status.HTTP_409_CONFLICT, {"code": "conversation_full"}) from None
    except chat.ConversationOutdatedError:
        raise HTTPException(status.HTTP_409_CONFLICT, {"code": "conversation_outdated"}) from None
    db.commit()
    return TurnStream(
        chat.run_turn(
            session_factory,  # type: ignore[arg-type]
            llm,
            principal,
            conv_id,
            retriever,
            toolset,
            design_id=body.design_id,
        )
    )
