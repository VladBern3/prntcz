"""AI operations metrics from stored assistant turns (M8).

Answers "is prnter healthy and what does it cost?" without a dashboard tool: latency percentiles,
outcomes (errors, refusals, blocks), token usage and cache share, estimated cost per conversation,
tool failures, retrieval health. Computed from `chat_messages.meta`, which never contains raw
prompts or customer text. Langfuse has the per-trace detail; this is the summary.
"""

from collections import Counter
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.llm import Completion, estimate_cost_usd
from app.core.config import get_settings
from app.models import ChatMessage


def _pct(values: list[int], q: float) -> int | None:
    """Nearest-rank percentile; None without data."""
    if not values:
        return None
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, max(0, round(q * len(ordered)) - 1))]


def completion_of(meta: dict) -> Completion:
    """Token usage of one stored assistant turn."""
    return Completion(
        model=meta.get("model") or "",
        input_tokens=meta.get("input_tokens") or 0,
        output_tokens=meta.get("output_tokens") or 0,
        cache_read_tokens=meta.get("cache_read_tokens") or 0,
        cache_write_tokens=meta.get("cache_write_tokens") or 0,
    )


def turn_cost_usd(meta: dict | None) -> float | None:
    """Estimated cost of one stored assistant turn (None for unknown models)."""
    return estimate_cost_usd(completion_of(meta or {}), get_settings().llm_prices)


def summary(db: Session, days: int = 7, now: datetime | None = None) -> dict:
    s = get_settings()
    since = (now or datetime.now(UTC)) - timedelta(days=days)
    rows = db.execute(
        select(ChatMessage.conversation_id, ChatMessage.meta).where(
            ChatMessage.role == "assistant", ChatMessage.created_at >= since
        )
    ).all()

    outcomes: Counter = Counter()
    retrieval: Counter = Counter()
    tools: dict[str, Counter] = {}
    latency, first_token = [], []
    tokens = Counter()
    cost = 0.0
    fallbacks = blocked = flagged = 0
    conversations = set()
    for conv_id, meta in rows:
        meta = meta or {}
        conversations.add(conv_id)
        outcomes[meta.get("outcome") or "unknown"] += 1
        if meta.get("latency_ms"):
            latency.append(meta["latency_ms"])
        if meta.get("first_token_ms"):
            first_token.append(meta["first_token_ms"])
        c = completion_of(meta)
        tokens.update(
            input=c.input_tokens,
            output=c.output_tokens,
            cache_read=c.cache_read_tokens,
            cache_write=c.cache_write_tokens,
        )
        cost += estimate_cost_usd(c, s.llm_prices) or 0
        fallbacks += bool(meta.get("fallback_used"))
        guard = meta.get("guard") or {}
        blocked += bool(guard.get("blocked"))
        flagged += bool(guard.get("input"))
        retrieval[(meta.get("retrieval") or {}).get("status") or "none"] += 1
        for t in meta.get("tools") or []:
            stats = tools.setdefault(t.get("name", "?"), Counter())
            stats["calls"] += 1
            stats["errors"] += not t.get("ok", True)
            stats["denied"] += t.get("authz") == "denied"

    turns = len(rows)
    prompt_tokens = tokens["input"] + tokens["cache_read"] + tokens["cache_write"]
    return {
        "days": days,
        "turns": turns,
        "conversations": len(conversations),
        "outcomes": dict(outcomes),
        "error_rate": round(outcomes["error"] / turns, 3) if turns else None,
        "latency_ms": {"p50": _pct(latency, 0.5), "p95": _pct(latency, 0.95)},
        "first_token_ms": {"p50": _pct(first_token, 0.5), "p95": _pct(first_token, 0.95)},
        "tokens": dict(tokens),
        "cache_read_share": round(tokens["cache_read"] / prompt_tokens, 3)
        if prompt_tokens
        else None,
        "cost_usd": {
            "total": round(cost, 4),
            "per_conversation": round(cost / len(conversations), 4) if conversations else None,
            "per_turn": round(cost / turns, 4) if turns else None,
        },
        "fallback_used": fallbacks,
        "guard": {"blocked": blocked, "input_flagged": flagged},
        "retrieval": dict(retrieval),
        "tools": {name: dict(c) for name, c in sorted(tools.items())},
    }
