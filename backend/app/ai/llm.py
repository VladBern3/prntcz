"""LLM adapter: one narrow interface the chat service depends on.

`AnthropicLLM` is the production implementation (Claude Messages API, streaming). `FakeLLM` is a
deterministic stand-in for tests and for running the app without credentials.

Across turns, history is plain text: we store only final assistant text, never thinking blocks.
Within one turn the agent loop (app/ai/agent.py) appends each response's content blocks
unchanged (thinking + tool_use) before the tool results, so the history stays append-only, which
Opus 5.5's conversation check requires.
"""

import html
import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from typing import Literal, Protocol

import anthropic

from app.core.config import Settings, get_settings

FALLBACK_BETA = "server-side-fallback-2026-07-01"


@dataclass(frozen=True)
class Turn:
    role: Literal["user", "assistant"]
    content: str


def as_messages(turns: list[Turn]) -> list[dict]:
    return [{"role": t.role, "content": t.content} for t in turns]


@dataclass(frozen=True)
class ToolCall:
    id: str
    name: str
    input: object  # unvalidated: may be anything the model produced


@dataclass
class Completion:
    """Filled in by the stream once it finishes."""

    model: str = ""
    stop_reason: str | None = None
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0
    fallback_used: bool = False
    latency_ms: int = 0
    first_token_ms: int | None = None
    content: list = field(default_factory=list)  # response blocks, sent back as-is in a tool loop
    tool_calls: list[ToolCall] = field(default_factory=list)
    extra: dict = field(default_factory=dict)

    @property
    def refused(self) -> bool:
        return self.stop_reason == "refusal"


class LLMError(Exception):
    """Provider failure mapped to a stable code; `retryable` = the client may offer a retry."""

    def __init__(self, code: str, retryable: bool) -> None:
        super().__init__(code)
        self.code = code
        self.retryable = retryable


class LLM(Protocol):
    model: str

    def stream(
        self,
        system: str | list[str],
        messages: list[dict],
        result: Completion,
        tools: list[dict] | None = None,
    ) -> Iterator[str]:
        """Yield text deltas; fill `result` when done. Raise LLMError on failure.

        `system` may be several blocks (stable prompt, then the catalog summary)."""
        ...


def _map_error(exc: Exception) -> LLMError:
    match exc:
        case anthropic.RateLimitError() | anthropic.OverloadedError():
            return LLMError("busy", retryable=True)
        case anthropic.APITimeoutError() | anthropic.APIConnectionError():
            return LLMError("unavailable", retryable=True)
        case anthropic.AuthenticationError() | anthropic.PermissionDeniedError():
            return LLMError("not_configured", retryable=False)
        case anthropic.BadRequestError():
            return LLMError("bad_request", retryable=False)
        case anthropic.APIStatusError() if exc.status_code >= 500:
            return LLMError("unavailable", retryable=True)
        case _:
            return LLMError("unavailable", retryable=False)


class AnthropicLLM:
    def __init__(self, settings: Settings | None = None, client: anthropic.Anthropic | None = None):
        s = settings or get_settings()
        self.model = s.llm_model
        self._s = s
        if client is None:
            key = s.anthropic_api_key.get_secret_value() if s.anthropic_api_key else None
            # max_retries=1: a chat user is waiting; one quick retry, then a clear error.
            client = anthropic.Anthropic(api_key=key, timeout=s.llm_timeout_s, max_retries=1)
        self._client = client

    def stream(
        self,
        system: str | list[str],
        messages: list[dict],
        result: Completion,
        tools: list[dict] | None = None,
    ) -> Iterator[str]:
        s = self._s
        params: dict = {
            "model": self.model,
            "max_tokens": s.llm_max_tokens,
            "system": _system_blocks(system, s.llm_prompt_cache),
            "messages": messages,
            "output_config": {"effort": s.llm_effort},
        }
        if s.llm_prompt_cache:
            # Tail of the conversation: the API moves this breakpoint forward as the loop grows,
            # so each agent step re-reads the previous step's prefix from the cache.
            params["cache_control"] = {"type": "ephemeral"}
        if tools:
            params["tools"] = tools
        if s.llm_fallbacks:
            params |= {"betas": [FALLBACK_BETA], "fallbacks": "default"}

        started = time.perf_counter()
        try:
            with self._client.beta.messages.stream(**params) as stream:
                for event in stream:
                    if event.type == "content_block_delta" and event.delta.type == "text_delta":
                        if result.first_token_ms is None:
                            result.first_token_ms = int((time.perf_counter() - started) * 1000)
                        yield event.delta.text
                final = stream.get_final_message()
        except anthropic.APIError as exc:
            raise _map_error(exc) from exc
        except TypeError as exc:
            # The SDK raises TypeError when no credentials resolve (no key, no `ant` profile).
            if "authentication" in str(exc):
                raise LLMError("not_configured", retryable=False) from exc
            raise

        u = final.usage
        result.model = final.model
        result.stop_reason = final.stop_reason
        result.input_tokens = u.input_tokens or 0
        result.output_tokens = u.output_tokens or 0
        result.cache_read_tokens = u.cache_read_input_tokens or 0
        result.cache_write_tokens = u.cache_creation_input_tokens or 0
        iterations = getattr(u, "iterations", None) or []
        result.fallback_used = any(getattr(i, "type", "") == "fallback_message" for i in iterations)
        result.latency_ms = int((time.perf_counter() - started) * 1000)
        result.content = list(final.content)
        result.tool_calls = [
            ToolCall(b.id, b.name, b.input) for b in final.content if b.type == "tool_use"
        ]


def _system_blocks(system: str | list[str], cache: bool) -> list[dict] | str:
    """Tools + system are the same for every customer: one explicit breakpoint after the last
    system block caches them across all conversations (render order: tools, system, messages)."""
    blocks = [system] if isinstance(system, str) else [b for b in system if b]
    if not cache:
        return "\n\n".join(blocks)
    out: list[dict] = [{"type": "text", "text": b} for b in blocks]
    out[-1]["cache_control"] = {"type": "ephemeral"}
    return out


@dataclass
class FakeStep:
    """One scripted model response: text chunks and/or tool calls as (name, input)."""

    text: list[str] = field(default_factory=list)
    tool_calls: list[tuple[str, object]] = field(default_factory=list)


class FakeLLM:
    """Deterministic LLM for tests.

    `steps` scripts responses in order (tool calls included); once they run out, `reply` maps the
    latest customer message to answer chunks.
    """

    model = "fake-llm"

    def __init__(
        self,
        reply: Callable[[str], list[str]] | None = None,
        error: LLMError | None = None,
        stop_reason: str = "end_turn",
        steps: list[FakeStep] | None = None,
    ) -> None:
        self._reply = reply or (lambda text: ["Echo: ", text])
        self._error = error
        self._stop_reason = stop_reason
        self._steps = list(steps or [])
        self.calls: list[tuple[str, list[dict], list[dict] | None]] = []

    def stream(
        self,
        system: str | list[str],
        messages: list[dict],
        result: Completion,
        tools: list[dict] | None = None,
    ) -> Iterator[str]:
        system = system if isinstance(system, str) else "\n\n".join(system)
        self.calls.append((system, list(messages), tools))
        if self._error:
            raise self._error
        if self._steps:
            step = self._steps.pop(0)
            chunks, calls = step.text, step.tool_calls
        else:
            chunks, calls = self._reply(customer_text(_last_user_text(messages))), []
        yield from chunks
        n = len(self.calls)
        result.tool_calls = [ToolCall(f"toolu_{n}_{i}", c[0], c[1]) for i, c in enumerate(calls)]
        result.content = ([{"type": "text", "text": "".join(chunks)}] if chunks else []) + [
            {"type": "tool_use", "id": c.id, "name": c.name, "input": c.input}
            for c in result.tool_calls
        ]
        result.model = self.model
        result.stop_reason = "tool_use" if calls else self._stop_reason
        result.input_tokens = len(str(messages)) // 4 + len(system) // 4
        result.output_tokens = sum(len(c) for c in chunks) // 4
        result.first_token_ms = 1
        result.latency_ms = 2


def _last_user_text(messages: list[dict]) -> str:
    for m in reversed(messages):
        if m["role"] == "user" and isinstance(m["content"], str):
            return m["content"]
    return ""


def estimate_cost_usd(c: Completion, prices: dict[str, tuple[float, float, float]]) -> float | None:
    """Rough estimate for traces (5-minute cache writes at 1.25x input)."""
    price = prices.get(c.model)
    if price is None:
        return None
    p_in, p_out, p_cache = price
    usd = (
        (c.input_tokens + 1.25 * c.cache_write_tokens) * p_in
        + c.cache_read_tokens * p_cache
        + c.output_tokens * p_out
    )
    return round(usd / 1_000_000, 6)


def customer_text(content: str) -> str:
    """The customer's own words from a knowledge-wrapped turn (FakeLLM echo, logs)."""
    start, end = "<customer_message>\n", "\n</customer_message>"
    if start in content and content.endswith(end):
        return html.unescape(content.split(start, 1)[1][: -len(end)])
    return content
