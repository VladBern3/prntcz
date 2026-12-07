"""prnter's agent loop on the Messages API: model -> tools -> model ... -> answer.

Bounded per turn: at most `agent_max_steps` model calls and `agent_max_tool_calls` tool runs, and
no new step after `agent_turn_timeout_s`. Tools run only when the response ended with
`stop_reason == "tool_use"` (never after `refusal` or `max_tokens`, whose tool input may be cut
off). Each response's content is appended unchanged, followed by all its tool results in one user
message. Tool failures go back to the model as `is_error` results; nothing is retried blindly.
"""

import json
import time
from collections.abc import Iterator
from dataclasses import dataclass

from app.ai.llm import LLM, Completion
from app.ai.tools.base import ToolContext, ToolOutcome, Toolset
from app.core.config import get_settings

STEP_LIMIT_TEXT = (
    "Omlouvám se, tuto odpověď se mi nepodařilo dokončit. / Sorry, I couldn't finish this answer."
)


# A step's text is held back until it is this long or the step ends: a short note written right
# before a tool call is dropped instead of shown. Costs < 1 s before the answer starts streaming.
HOLD_CHARS = 200


@dataclass(frozen=True)
class AgentEvent:
    type: str  # delta | tool
    text: str = ""
    tool: ToolOutcome | None = None


def _add(total: Completion, c: Completion) -> None:
    total.model = c.model or total.model
    total.stop_reason = c.stop_reason
    total.input_tokens += c.input_tokens
    total.output_tokens += c.output_tokens
    total.cache_read_tokens += c.cache_read_tokens
    total.cache_write_tokens += c.cache_write_tokens
    total.fallback_used = total.fallback_used or c.fallback_used
    total.extra["steps"] = total.extra.get("steps", 0) + 1
    total.extra.setdefault("step_usage", []).append(
        {
            "input": c.input_tokens,
            "cache_read": c.cache_read_tokens,
            "cache_write": c.cache_write_tokens,
            "output": c.output_tokens,
            "first_token_ms": c.first_token_ms,
            "latency_ms": c.latency_ms,
            "tools": [t.name for t in c.tool_calls],
        }
    )


def _ms(started: float) -> int:
    return int((time.perf_counter() - started) * 1000)


def _release(held: list[str], after_text: bool) -> Iterator["AgentEvent"]:
    if after_text:
        yield AgentEvent("delta", "\n\n")  # separates text from before and after tool calls
    for chunk in held:
        yield AgentEvent("delta", chunk)


def _limit(call_id: str, name: str) -> ToolOutcome:
    msg = "Tool budget for this answer is used up. Answer with what you already know."
    return ToolOutcome(
        call_id,
        name,
        False,
        json.dumps({"error": "limit_reached", "message": msg}),
        error="limit_reached",
    )


def run_agent(
    llm: LLM,
    system: str | list[str],
    messages: list[dict],
    toolset: Toolset,
    ctx: ToolContext,
    total: Completion,
) -> Iterator[AgentEvent]:
    """Yield text deltas and tool outcomes; `total` accumulates usage over all steps."""
    s = get_settings()
    started = time.perf_counter()
    deadline = time.monotonic() + s.agent_turn_timeout_s
    tools = toolset.definitions() or None
    tool_runs = 0
    wrote_text = False
    try:
        for _ in range(s.agent_max_steps):
            if time.monotonic() > deadline:
                break
            step = Completion()
            stream = llm.stream(system, messages, step, tools)
            held: list[str] = []  # start of this step's text, not shown yet
            streaming = False
            try:
                for delta in stream:
                    if streaming:
                        yield AgentEvent("delta", delta)
                        continue
                    held.append(delta)
                    if sum(map(len, held)) >= HOLD_CHARS:
                        streaming = True
                        total.first_token_ms = total.first_token_ms or _ms(started)
                        yield from _release(held, wrote_text)
                        wrote_text = True
            finally:
                stream.close()  # releases the HTTP stream if the client went away mid-answer
                _add(total, step)
            if step.stop_reason == "tool_use" and step.tool_calls and not streaming:
                held = []  # a short note before a tool call ("checking the catalog") is dropped
            if held and not streaming:
                total.first_token_ms = total.first_token_ms or _ms(started)
                yield from _release(held, wrote_text)
                wrote_text = True
            if step.stop_reason != "tool_use" or not step.tool_calls:
                return

            messages.append({"role": "assistant", "content": step.content})
            results = []
            for call in step.tool_calls:
                if tool_runs >= s.agent_max_tool_calls or time.monotonic() > deadline:
                    out = _limit(call.id, call.name)
                else:
                    tool_runs += 1
                    out = toolset.execute(call.id, call.name, call.input, ctx)
                yield AgentEvent("tool", tool=out)
                result = {"type": "tool_result", "tool_use_id": call.id, "content": out.content}
                if not out.ok:
                    result["is_error"] = True
                results.append(result)
            messages.append({"role": "user", "content": results})

        # Out of steps or time while the model still wanted tools: end with a clear message.
        total.stop_reason = "max_steps"
        yield AgentEvent("delta", ("\n\n" if wrote_text else "") + STEP_LIMIT_TEXT)
    finally:
        total.latency_ms = _ms(started)
