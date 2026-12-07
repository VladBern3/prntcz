"""Admin chat review (M12): prnter conversations with per-turn cost and trace metadata."""

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel

ChatFlag = Literal["errors", "blocked", "tools", "ordered"]
ChatSort = Literal["recent", "cost"]


class LinkedOrder(BaseModel):
    id: uuid.UUID
    number: int
    status: str
    total_minor: int
    currency: str
    created_at: datetime


class ChatSummary(BaseModel):
    id: uuid.UUID
    started_at: datetime
    last_at: datetime
    customer: str | None  # account email; None for a guest
    messages: int
    turns: int  # assistant answers
    cost_usd: float
    errors: int
    blocked: int
    tool_calls: int
    first_question: str  # first customer message, shortened
    orders: list[int]  # order numbers of the same customer


class ChatTotals(BaseModel):
    days: int
    conversations: int
    turns: int
    cost_usd: float
    cost_per_conversation: float | None


class ChatList(BaseModel):
    totals: ChatTotals
    items: list[ChatSummary]


class TurnTrace(BaseModel):
    """What happened behind one assistant answer (no prompts, no tool payloads)."""

    outcome: str | None
    error: str | None
    model: str | None
    prompt: str | None
    input_tokens: int
    output_tokens: int
    cache_read_tokens: int
    cache_write_tokens: int
    cost_usd: float | None
    latency_ms: int | None
    first_token_ms: int | None
    steps: int
    fallback_used: bool
    tools: list[dict]
    retrieval: dict | None
    sources: list[dict]
    proposals: int
    guard: dict | None
    trace_id: str | None


class ChatMessageOut(BaseModel):
    id: int
    role: str
    content: str
    created_at: datetime
    trace: TurnTrace | None  # assistant answers only


class ChatDetail(BaseModel):
    summary: ChatSummary
    prompt_version: str
    messages: list[ChatMessageOut]
    orders: list[LinkedOrder]
