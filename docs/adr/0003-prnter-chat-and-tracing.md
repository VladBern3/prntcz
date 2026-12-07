# ADR 0003 — prnter chat: LLM adapter, streaming and tracing

- Status: accepted
- Date: 2026-12-07

## Context

M2 adds the assistant: a versioned system prompt, a streamed chat in the bottom-right corner and
tracing. Later milestones add RAG (M3), tools and permissions (M4), injection defence (M5) and
caching (M6), so the design must leave room for them.

## Decisions

**Model and request shape.** `claude-opus-5-5` (owner's choice), effort `low` (short chat
answers; Opus 5.5 defaults to `medium`). Thinking is always on for this model, so the `thinking`
parameter is omitted. Server-side refusal fallbacks are on (`fallbacks: "default"`, beta
`server-side-fallback-2026-07-01`); `LLM_FALLBACKS=false` turns them off. A final
`stop_reason: "refusal"` replaces any partial text with a fixed bilingual message.

**Own thin adapter** (`app/ai/llm.py`) instead of calling the SDK from routes: one `LLM`
protocol, `AnthropicLLM` and a deterministic `FakeLLM` (tests, and `LLM_PROVIDER=fake` for
offline UI work; refused in production). SDK errors map to stable codes
(`busy`, `unavailable`, `not_configured`, `bad_request`); one SDK retry, then a clear error.

**History.** Only final text is stored; the last `CHAT_HISTORY_MESSAGES` (20) are sent as plain
text turns, merged so roles alternate. No thinking blocks are replayed, so Opus 5.5's
history-editing check does not apply. Each conversation records its prompt id
(`prnter@v1#<sha>`); after a prompt change the API returns 409 `conversation_outdated` and the
widget starts a new conversation — a conversation never mixes prompt versions.

**Streaming.** `POST /api/v1/chat/sessions/{id}/messages` returns SSE (`start`, `delta`,
`done`, `error`); `done.text` is authoritative. The turn is a sync generator run in worker
threads with its own DB sessions. A `StreamingResponse` subclass always closes the generator
after the response ends: on client disconnect Starlette otherwise abandons it until garbage
collection (found in a browser test: the upstream stream stayed open and the partial answer was
never stored). Stopped answers are stored with `outcome: "interrupted"`.

**Limits.** Message ≤ 2000 chars (control characters stripped), ≤ 200 messages per
conversation, in-memory sliding windows: 10/min and 200/day per session or user, 30/min per IP
(429 + `Retry-After`). Per-process only — needs a shared store with several replicas.

**Tracing: Langfuse Cloud** (changed from self-hosted: several heavy containers for a pet
project). Off unless both keys are set; failures never break the chat. A mask function redacts
emails, phone and card numbers in every exported field; the trace user id is a salted hash;
the session id is the random conversation id. Each turn is one `generation` with model, prompt
version, usage (incl. cache tokens), estimated cost, latency, time to first token, stop reason
and fallback flag. Observations are created with `start_observation` (not context managers),
because the stream moves between threads. The same metadata is stored on the assistant message
(`chat_messages.meta`).

## Consequences

- Tools (M4) will extend `LLM.stream` with tool-use turns; the event protocol already has room
  for new event types.
- The prompt is the first line of defence only; M5 adds input/output checks and an LLM judge.
- The PII regexes are heuristics (phone-like numbers can be over-masked); fine for traces.
