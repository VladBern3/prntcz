"""prnter chat: conversations, bounded history and one streamed assistant turn.

The service is transport-agnostic: `run_turn` yields typed events; the API layer turns them
into SSE. Identity comes from the verified Principal only.
"""

import html
import logging
import uuid
from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager
from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.ai import prompts
from app.ai.agent import run_agent
from app.ai.guards import check_output, scan_input
from app.ai.llm import LLM, Completion, LLMError, Turn, as_messages
from app.ai.observability import start_generation
from app.ai.rag.retrieval import Retrieval, render_context
from app.ai.tools.base import ToolContext, Toolset
from app.ai.tools.shop import catalog_summary
from app.core.authz import Principal, ensure_owner, owner_fields
from app.core.config import get_settings
from app.models import ChatMessage, Conversation

REFUSAL_TEXT = (
    "Omlouvám se, s tímto vám nemohu pomoci. / Sorry, I can't help with that. "
    "Kontakt / Contact: {email}"
)
INTERRUPTED = "interrupted"
log = logging.getLogger(__name__)


class ConversationFullError(Exception):
    pass


class ConversationOutdatedError(Exception):
    """The system prompt changed since the conversation started; start a new one."""


@dataclass(frozen=True)
class Event:
    type: str  # start | sources | delta | tool | design_patch_proposed | done | error
    data: dict


def create_conversation(db: Session, principal: Principal) -> Conversation:
    conv = Conversation(prompt_version=prompts.load("prnter").id, **owner_fields(principal))
    db.add(conv)
    db.flush()
    return conv


def get_conversation(db: Session, principal: Principal, conv_id: uuid.UUID) -> Conversation:
    return ensure_owner(db.get(Conversation, conv_id), principal)


def list_messages(db: Session, conv: Conversation) -> list[ChatMessage]:
    return list(
        db.scalars(
            select(ChatMessage)
            .where(ChatMessage.conversation_id == conv.id)
            .order_by(ChatMessage.id)
        )
    )


def _history(db: Session, conv: Conversation, limit: int) -> list[Turn]:
    """Most recent `limit` messages as alternating turns starting with the user.

    Consecutive same-role messages (a user turn whose answer failed) are merged.
    """
    rows = list(
        db.scalars(
            select(ChatMessage)
            .where(ChatMessage.conversation_id == conv.id)
            .order_by(ChatMessage.id.desc())
            .limit(limit)
        )
    )[::-1]
    turns: list[Turn] = []
    for m in rows:
        if not m.content:
            continue
        if turns and turns[-1].role == m.role:
            turns[-1] = Turn(m.role, f"{turns[-1].content}\n\n{m.content}")  # type: ignore[arg-type]
        else:
            turns.append(Turn(m.role, m.content))  # type: ignore[arg-type]
    while turns and turns[0].role != "user":
        turns.pop(0)
    return turns


def add_user_message(db: Session, conv: Conversation, content: str) -> ChatMessage:
    s = get_settings()
    if prompts.load("prnter").id != conv.prompt_version:
        raise ConversationOutdatedError
    count = db.scalar(
        select(func.count()).select_from(ChatMessage).where(ChatMessage.conversation_id == conv.id)
    )
    if (count or 0) >= s.chat_max_messages_per_conversation:
        raise ConversationFullError
    msg = ChatMessage(conversation_id=conv.id, role="user", content=content)
    db.add(msg)
    db.flush()
    return msg


SHORT_FOLLOW_UP_CHARS = 80


def retrieval_query(history: list[Turn]) -> str:
    """Search text for the latest turn.

    Short follow-ups ("and how much is it?") carry little meaning on their own, so the previous
    customer message is prepended. Longer messages are searched as they are (topic switches).
    """
    current = history[-1].content
    if len(current) >= SHORT_FOLLOW_UP_CHARS:
        return current
    previous = next((t.content for t in reversed(history[:-1]) if t.role == "user"), "")
    return f"{previous[-300:]}\n{current}".strip()


def with_knowledge(history: list[Turn], retrieval: Retrieval) -> list[Turn]:
    """Prepend retrieved knowledge to the latest user turn (only there: earlier turns stay plain).

    The customer's text is escaped so it cannot close its block or fake a knowledge block.
    """
    last = history[-1]
    content = (
        f"{render_context(retrieval)}\n\n<customer_message>\n"
        f"{html.escape(last.content, quote=False)}\n</customer_message>"
    )
    return [*history[:-1], Turn("user", content)]


def run_turn(
    session_factory: Callable[[], AbstractContextManager[Session]],
    llm: LLM,
    principal: Principal,
    conv_id: uuid.UUID,
    retriever: Callable[[str], Retrieval],
    toolset: Toolset,
    design_id: uuid.UUID | None = None,
) -> Iterator[Event]:
    """Stream one assistant answer to the latest user message and persist it.

    Runs inside the response generator, so it opens its own DB sessions. Whatever happens
    (error, refusal, client disconnect) the assistant message is stored with its outcome.
    `design_id` is the caller's open design (ownership checked by the API and again by tools).
    """
    s = get_settings()
    prompt = prompts.load("prnter")
    with session_factory() as db:
        conv = get_conversation(db, principal, conv_id)
        history = _history(db, conv, s.chat_history_messages)
        catalog = catalog_summary(db)

    retrieval = retriever(retrieval_query(history))
    model_history = as_messages(with_knowledge(history, retrieval))
    tools = toolset.for_principal(principal)
    ctx = ToolContext(principal=principal, session_factory=session_factory, design_id=design_id)
    sources = [h.source for h in retrieval.hits]
    retrieval_meta = {
        "status": retrieval.status,
        "best_score": retrieval.best_score,
        "chunks": [{"id": h.chunk_id, "score": h.score} for h in retrieval.hits],
        "latency_ms": retrieval.latency_ms,
    }

    input_flags = scan_input(history[-1].content)
    if input_flags:
        log.info("possible prompt injection in conversation %s: %s", conv_id, input_flags)

    owner = str(principal.user_id or principal.session_id)
    gen = start_generation(
        name="prnter.chat",
        conversation_id=str(conv_id),
        owner=owner,
        prompt_id=prompt.id,
        model=llm.model,
        model_parameters={"effort": s.llm_effort, "max_tokens": s.llm_max_tokens},
        input=list(model_history),
        metadata={
            "retrieval": retrieval_meta,
            "tools": list(tools.tools),
            "design_open": design_id is not None,
            "input_flags": input_flags,
        },
    )
    completion = Completion()
    parts: list[str] = []
    tool_log: list[dict] = []
    tool_outputs: list[str] = []
    proposals: list[dict] = []
    first_token_at: datetime | None = None
    error: LLMError | None = None
    outcome = INTERRUPTED
    yield Event("start", {"conversation_id": str(conv_id)})
    if sources:
        yield Event("sources", {"sources": sources})
    system = [prompt.text, catalog]  # both stable: cached together with the tools
    agent = run_agent(llm, system, model_history, tools, ctx, completion)
    try:
        for ev in agent:
            if ev.tool is not None:
                out = ev.tool
                tool_log.append(out.meta())
                if out.ok:
                    tool_outputs.append(out.content)
                gen.tool(out.name, input=out.input, output=out.content, meta=out.meta())
                yield Event("tool", {"name": out.name, "ok": out.ok})
                if out.event is not None:
                    kind, data = out.event
                    proposals.append(data)
                    yield Event(kind, data)
                continue
            if first_token_at is None:
                first_token_at = datetime.now(UTC)
            parts.append(ev.text)
            yield Event("delta", {"text": ev.text})
        outcome = completion.stop_reason or "end_turn"
    except LLMError as e:
        error = e
        outcome = "error"
    except Exception:  # bug or unexpected SDK failure: log it, never leave the client hanging
        log.exception("chat turn failed")
        error = LLMError("unavailable", retryable=False)
        outcome = "error"
    finally:
        agent.close()  # stops the model stream if the client went away mid-answer
        text = "".join(parts)
        if completion.refused:
            # Discard partial output of a refused turn; never show or replay it.
            text = REFUSAL_TEXT.format(email=s.support_email)
            proposals = []
        guard = check_output(text, prompt.text, tool_outputs)
        if guard.blocked:
            # Already streamed deltas are superseded by the authoritative `done.text`.
            log.warning("answer blocked in conversation %s: %s", conv_id, guard.blocked)
            text = REFUSAL_TEXT.format(email=s.support_email)
            proposals = []
            if error is None:
                outcome = "blocked"
        guard_meta = {"input": input_flags, **guard.meta()}
        gen.metadata["guard"] = guard_meta
        gen.finish(
            text,
            completion,
            error=error.code if error else (None if outcome != INTERRUPTED else INTERRUPTED),
            completion_start=first_token_at,
        )
        with session_factory() as db:
            msg = ChatMessage(
                conversation_id=conv_id,
                role="assistant",
                content=text,
                meta={
                    "outcome": outcome,
                    "error": error.code if error else None,
                    "model": completion.model or llm.model,
                    "prompt": prompt.id,
                    "input_tokens": completion.input_tokens,
                    "output_tokens": completion.output_tokens,
                    "cache_read_tokens": completion.cache_read_tokens,
                    "cache_write_tokens": completion.cache_write_tokens,
                    "fallback_used": completion.fallback_used,
                    "latency_ms": completion.latency_ms,
                    "first_token_ms": completion.first_token_ms,
                    "trace_id": gen.trace_id,
                    "steps": completion.extra.get("steps", 0),
                    "retrieval": retrieval_meta,
                    "tools": tool_log,
                    "sources": sources if not completion.refused else [],
                    "proposals": proposals,
                    "guard": guard_meta,
                },
            )
            db.add(msg)
            db.commit()
            msg_id = msg.id

    if error is not None:
        yield Event("error", {"code": error.code, "retryable": error.retryable})
    else:
        yield Event("done", {"message_id": msg_id, "stop_reason": outcome, "text": text})
