"""Admin review of prnter conversations (M12): what customers asked, what prnter answered, what
each answer cost and what happened behind it (tools, retrieval, guards) — from our own tables.

Langfuse keeps the full traces (prompts, raw model I/O); here only what the customer saw plus
`chat_messages.meta`. Conversations are personal data: admin-only, every opened conversation is
audit-logged, and retention (90 days) still applies.
"""

import uuid
from collections import defaultdict
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.authz import Principal
from app.models import AuditEvent, ChatMessage, Conversation, Order, User
from app.schemas.admin_chats import (
    ChatDetail,
    ChatFlag,
    ChatList,
    ChatMessageOut,
    ChatSort,
    ChatSummary,
    ChatTotals,
    LinkedOrder,
    TurnTrace,
)
from app.services.ai_metrics import turn_cost_usd

QUESTION_CHARS = 140


def _trace(meta: dict | None) -> TurnTrace:
    m = meta or {}
    return TurnTrace(
        outcome=m.get("outcome"),
        error=m.get("error"),
        model=m.get("model"),
        prompt=m.get("prompt"),
        input_tokens=m.get("input_tokens") or 0,
        output_tokens=m.get("output_tokens") or 0,
        cache_read_tokens=m.get("cache_read_tokens") or 0,
        cache_write_tokens=m.get("cache_write_tokens") or 0,
        cost_usd=turn_cost_usd(m),
        latency_ms=m.get("latency_ms"),
        first_token_ms=m.get("first_token_ms"),
        steps=m.get("steps") or 0,
        fallback_used=bool(m.get("fallback_used")),
        tools=m.get("tools") or [],
        retrieval=m.get("retrieval"),
        sources=m.get("sources") or [],
        proposals=len(m.get("proposals") or []),
        guard=m.get("guard"),
        trace_id=m.get("trace_id"),
    )


def _owner_key(c: Conversation | Order) -> tuple[str, uuid.UUID] | None:
    if c.owner_user_id:
        return ("user", c.owner_user_id)
    if c.owner_session_id:
        return ("session", c.owner_session_id)
    return None


def _orders_by_owner(db: Session, convs: list[Conversation]) -> dict[tuple, list[Order]]:
    users = {c.owner_user_id for c in convs if c.owner_user_id}
    sessions = {c.owner_session_id for c in convs if not c.owner_user_id and c.owner_session_id}
    if not users and not sessions:
        return {}
    cond = Order.owner_user_id.in_(users) if users else None
    if sessions:
        s_cond = Order.owner_session_id.in_(sessions) & Order.owner_user_id.is_(None)
        cond = s_cond if cond is None else cond | s_cond
    out: dict[tuple, list[Order]] = defaultdict(list)
    for o in db.scalars(select(Order).where(cond).order_by(Order.number)):
        key = _owner_key(o)
        if key:
            out[key].append(o)
    return out


def _short(text: str) -> str:
    return text[:QUESTION_CHARS] + ("…" if len(text) > QUESTION_CHARS else "")


def _blocked(meta: dict | None) -> bool:
    return bool(((meta or {}).get("guard") or {}).get("blocked"))


def _summaries(
    db: Session, convs: list[Conversation], msgs: list[ChatMessage]
) -> list[ChatSummary]:
    by_conv: dict[uuid.UUID, list[ChatMessage]] = defaultdict(list)
    for m in msgs:
        by_conv[m.conversation_id].append(m)
    emails = dict(
        db.execute(
            select(User.id, User.email).where(
                User.id.in_({c.owner_user_id for c in convs if c.owner_user_id})
            )
        ).all()
    )
    orders = _orders_by_owner(db, convs)
    out = []
    for c in convs:
        ms = by_conv.get(c.id, [])
        answers = [m for m in ms if m.role == "assistant"]
        first_q = next((m.content for m in ms if m.role == "user"), "")
        out.append(
            ChatSummary(
                id=c.id,
                started_at=c.created_at,
                last_at=max((m.created_at for m in ms), default=c.created_at),
                customer=emails.get(c.owner_user_id) if c.owner_user_id else None,
                messages=len(ms),
                turns=len(answers),
                cost_usd=round(sum(turn_cost_usd(m.meta) or 0 for m in answers), 6),
                errors=sum((m.meta or {}).get("outcome") == "error" for m in answers),
                blocked=sum(_blocked(m.meta) for m in answers),
                tool_calls=sum(len((m.meta or {}).get("tools") or []) for m in answers),
                first_question=_short(first_q),
                orders=[o.number for o in orders.get(_owner_key(c), [])] if _owner_key(c) else [],
            )
        )
    return out


def _matches(s: ChatSummary, q: str) -> bool:
    q = q.strip().lower()
    if q.lstrip("#").isdigit() and int(q.lstrip("#")) in s.orders:
        return True
    return (
        q in (s.customer or "").lower() or str(s.id).startswith(q) or q in s.first_question.lower()
    )


def list_chats(
    db: Session,
    days: int = 7,
    q: str | None = None,
    flag: ChatFlag | None = None,
    sort: ChatSort = "recent",
    limit: int = 100,
    now: datetime | None = None,
) -> ChatList:
    """Conversations with activity in the last `days`. Totals count the answers in the period;
    each row's cost is the whole conversation."""
    since = (now or datetime.now(UTC)) - timedelta(days=days)
    active = select(ChatMessage.conversation_id).where(ChatMessage.created_at >= since).distinct()
    convs = list(db.scalars(select(Conversation).where(Conversation.id.in_(active))))
    msgs = list(
        db.scalars(
            select(ChatMessage)
            .where(ChatMessage.conversation_id.in_([c.id for c in convs]))
            .order_by(ChatMessage.created_at, ChatMessage.id)
        )
    )
    items = _summaries(db, convs, msgs)

    in_period = [m for m in msgs if m.role == "assistant" and m.created_at >= since]
    cost = round(sum(turn_cost_usd(m.meta) or 0 for m in in_period), 6)
    totals = ChatTotals(
        days=days,
        conversations=len(items),
        turns=len(in_period),
        cost_usd=cost,
        cost_per_conversation=round(cost / len(items), 6) if items else None,
    )

    if q:
        items = [s for s in items if _matches(s, q)]
    if flag == "errors":
        items = [s for s in items if s.errors]
    elif flag == "blocked":
        items = [s for s in items if s.blocked]
    elif flag == "tools":
        items = [s for s in items if s.tool_calls]
    elif flag == "ordered":
        items = [s for s in items if s.orders]
    key = (lambda s: s.cost_usd) if sort == "cost" else (lambda s: s.last_at)
    items.sort(key=key, reverse=True)
    return ChatList(totals=totals, items=items[:limit])


def get_chat(db: Session, actor: Principal, conv_id: uuid.UUID) -> ChatDetail | None:
    """One conversation with traces and the customer's orders. Opening it is audit-logged."""
    conv = db.get(Conversation, conv_id)
    if conv is None:
        return None
    msgs = list(
        db.scalars(
            select(ChatMessage)
            .where(ChatMessage.conversation_id == conv_id)
            .order_by(ChatMessage.created_at, ChatMessage.id)
        )
    )
    [summary] = _summaries(db, [conv], msgs)
    key = _owner_key(conv)
    orders = _orders_by_owner(db, [conv]).get(key, []) if key else []
    db.add(
        AuditEvent(
            actor_user_id=actor.user_id, action="chat.viewed", target=f"conversation:{conv_id}"
        )
    )
    db.commit()
    return ChatDetail(
        summary=summary,
        prompt_version=conv.prompt_version,
        messages=[
            ChatMessageOut(
                id=m.id,
                role=m.role,
                content=m.content,
                created_at=m.created_at,
                trace=_trace(m.meta) if m.role == "assistant" else None,
            )
            for m in msgs
        ],
        orders=[
            LinkedOrder(
                id=o.id,
                number=o.number,
                status=o.status,
                total_minor=o.total_minor,
                currency=o.currency,
                created_at=o.created_at,
            )
            for o in orders
        ],
    )
