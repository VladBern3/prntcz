"""LLM adapter: one narrow interface the chat service depends on.

`AnthropicLLM` is the production implementation (Claude Messages API, streaming). `FakeLLM` is a
deterministic stand-in for tests and for running the app without credentials.

History is sent as plain text turns: we store only final assistant text, never thinking blocks.
That keeps history append-only, which Opus 5.5's conversation check requires.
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

    def stream(self, system: str, history: list[Turn], result: Completion) -> Iterator[str]:
        """Yield text deltas; fill `result` when done. Raise LLMError on failure."""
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

    def stream(self, system: str, history: list[Turn], result: Completion) -> Iterator[str]:
        s = self._s
        params: dict = {
            "model": self.model,
            "max_tokens": s.llm_max_tokens,
            "system": system,
            "messages": [{"role": t.role, "content": t.content} for t in history],
            "output_config": {"effort": s.llm_effort},
        }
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


class FakeLLM:
    """Deterministic LLM for tests. `reply` maps the last user message to answer chunks."""

    model = "fake-llm"

    def __init__(
        self,
        reply: Callable[[str], list[str]] | None = None,
        error: LLMError | None = None,
        stop_reason: str = "end_turn",
    ) -> None:
        self._reply = reply or (lambda text: ["Echo: ", text])
        self._error = error
        self._stop_reason = stop_reason
        self.calls: list[tuple[str, list[Turn]]] = []

    def stream(self, system: str, history: list[Turn], result: Completion) -> Iterator[str]:
        self.calls.append((system, list(history)))
        if self._error:
            raise self._error
        chunks = self._reply(customer_text(history[-1].content))
        yield from chunks
        result.model = self.model
        result.stop_reason = self._stop_reason
        result.input_tokens = sum(len(t.content) for t in history) // 4 + len(system) // 4
        result.output_tokens = sum(len(c) for c in chunks) // 4
        result.first_token_ms = 1
        result.latency_ms = 2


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
