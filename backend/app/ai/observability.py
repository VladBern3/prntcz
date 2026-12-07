"""Tracing for LLM calls (Langfuse Cloud).

- Disabled (no-op) unless both Langfuse keys are configured; tests never send anything.
- PII is masked before export: emails, phone numbers and card-like numbers are replaced.
- Identities are pseudonymous: the trace user id is a salted hash, never an email or a raw id.
- Tracing must never break the chat: every exporter call is guarded.

Observations are created with `start_observation` (not context-bound) because the chat stream
is a generator that Starlette advances across worker threads; context managers spanning
`yield` would not survive that.
"""

import hashlib
import logging
import re
from dataclasses import dataclass, field
from datetime import datetime
from functools import lru_cache
from typing import Any

from app.ai.llm import Completion, estimate_cost_usd
from app.core.config import get_settings

log = logging.getLogger(__name__)

_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# Card-like: 13-19 digits, optionally separated by spaces or dashes.
_CARD = re.compile(r"\b(?:\d[ -]?){12,18}\d\b")
# Phone-like: optional +, 9-15 digits with common separators.
_PHONE = re.compile(r"(?<![\w])\+?\d[\d ()-]{7,17}\d(?![\w])")


def redact(text: str) -> str:
    text = _EMAIL.sub("[email]", text)
    text = _CARD.sub("[card]", text)
    return _PHONE.sub("[phone]", text)


def mask(*, data: Any, **_: Any) -> Any:
    """Langfuse MaskFunction: applied to every input/output/metadata before export."""
    if isinstance(data, str):
        return redact(data)
    if isinstance(data, dict):
        return {k: mask(data=v) for k, v in data.items()}
    if isinstance(data, list | tuple):
        return [mask(data=v) for v in data]
    return data


def pseudonym(value: str) -> str:
    """Stable, non-reversible id for traces. Salted with the deployment's DB secret."""
    salt = get_settings().database_url.get_secret_value()
    return hashlib.sha256(f"{salt}|{value}".encode()).hexdigest()[:16]


@lru_cache
def _client():  # -> Langfuse | None
    s = get_settings()
    if not (s.langfuse_public_key and s.langfuse_secret_key):
        return None
    try:
        from langfuse import Langfuse

        return Langfuse(
            public_key=s.langfuse_public_key,
            secret_key=s.langfuse_secret_key.get_secret_value(),
            host=s.langfuse_host,
            environment=s.env,
            release=s.app_version,
            mask=mask,
        )
    except Exception:
        log.exception("Langfuse init failed; tracing disabled")
        return None


@dataclass
class Generation:
    """Handle for one LLM call. A no-op when tracing is disabled."""

    _obs: Any = None
    trace_id: str | None = None
    metadata: dict = field(default_factory=dict)

    def _suspicious(self, completion: Completion) -> bool:
        g = self.metadata.get("guard") or {}
        return completion.refused or bool(g.get("blocked") or g.get("flags") or g.get("input"))

    def tool(self, name: str, *, input: dict, output: str, meta: dict) -> None:
        """Record one finished tool call as a child observation (masked like everything else)."""
        if self._obs is None:
            return
        try:
            span = self._obs.start_observation(
                name=f"tool.{name}",
                as_type="tool",
                input=input,
                output=output,
                metadata=meta,
                level="DEFAULT" if meta.get("ok") else "WARNING",
                status_message=meta.get("error"),
            )
            span.end()
        except Exception:
            log.exception("Langfuse tool span failed")

    def finish(
        self,
        output: str,
        completion: Completion,
        *,
        error: str | None = None,
        completion_start: datetime | None = None,
    ) -> None:
        if self._obs is None:
            return
        try:
            usage = {
                "input": completion.input_tokens,
                "output": completion.output_tokens,
                "cache_read_input_tokens": completion.cache_read_tokens,
                "cache_creation_input_tokens": completion.cache_write_tokens,
            }
            cost = estimate_cost_usd(completion, get_settings().llm_prices)
            self._obs.update(
                output=output,
                model=completion.model or None,
                usage_details=usage,
                cost_details={"total": cost} if cost is not None else None,
                completion_start_time=completion_start,
                level="ERROR"
                if error
                else ("WARNING" if self._suspicious(completion) else "DEFAULT"),
                status_message=error or completion.stop_reason,
                metadata=self.metadata
                | {
                    "stop_reason": completion.stop_reason,
                    "fallback_used": completion.fallback_used,
                    "latency_ms": completion.latency_ms,
                    "first_token_ms": completion.first_token_ms,
                },
            )
            self._obs.end()
        except Exception:
            log.exception("Langfuse finish failed")


def start_generation(
    *,
    name: str,
    conversation_id: str,
    owner: str,
    prompt_id: str,
    model: str,
    model_parameters: dict,
    input: list[dict],
    metadata: dict | None = None,
) -> Generation:
    lf = _client()
    meta = {"prompt": prompt_id} | (metadata or {})
    if lf is None:
        return Generation(metadata=meta)
    try:
        from langfuse import propagate_attributes

        # Attributes are attached when the observation starts, so the context can close now.
        with propagate_attributes(
            user_id=pseudonym(owner),
            session_id=conversation_id,
            trace_name=name,
            version=prompt_id,
            tags=["prnter"],
        ):
            obs = lf.start_observation(
                name=name,
                as_type="generation",
                input=input,
                model=model,
                model_parameters=model_parameters,
                version=prompt_id,
                metadata=meta,
            )
        return Generation(_obs=obs, trace_id=getattr(obs, "trace_id", None), metadata=meta)
    except Exception:
        log.exception("Langfuse start failed")
        return Generation(metadata=meta)


def shutdown() -> None:
    lf = _client()
    if lf is not None:
        try:
            lf.shutdown()
        except Exception:
            log.exception("Langfuse shutdown failed")
