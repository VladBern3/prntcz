# ADR 0007 — Caching: provider prompt cache, catalog in the prefix, query vectors

- Status: accepted
- Date: 2026-12-07

## Context

Since M4 a priced answer costs 2–3 model calls. Each call resends the same ~5k tokens of tool
definitions and system prompt, then the growing conversation. The plan says to start with
provider prompt caching, measure before adding Redis, never share personalised answers between
users and never finalise orders from cached prices or stock.

## Decisions

**Two cache breakpoints** (`app/ai/llm.py`, `LLM_PROMPT_CACHE=true`). The render order is
tools → system → messages.
- An explicit `cache_control` on the last system block. Tools and system are the same for every
  customer, so this prefix is shared across all conversations for the 5-minute TTL.
- Top-level automatic `cache_control` for the message tail. Inside one turn the API moves it
  forward, so agent step *n+1* reads step *n*'s prefix (thinking and tool blocks stay unchanged).

Nothing in the prefix changes per request. The prompt is frozen per process, tools keep a fixed order
and filtered by role only, and there are no timestamps or user data. Customer text, knowledge
and tool results come after the breakpoint, so a cache entry never contains another customer's
data. The `false` setting sends a plain string system prompt with no breakpoints, for A/B runs.

**Catalog summary as a second system block** (prompt `prnter@v5`, `shop.catalog_summary`). It
lists product, colour, size and area codes with their sizes in mm and allowed methods, rebuilt
from the DB on every turn. The output is deterministic (ordered by id), so it is byte-identical
until the catalog changes; a catalog change simply creates a new prefix, so nothing needs
explicit invalidation. It has **no prices and no stock**: those still come only from
`calculate_quote` / `check_stock` in the same turn, which keeps the M5 grounding rule.
`get_catalog` stays as a fallback tool.

**Query-embedding LRU** (`QueryCache`, 512 entries, in-process). A vector depends only on the
model and the text (whitespace-normalised), so entries never go stale, and changing the model
restarts the process. Document embeddings are not cached here: ingest already skips unchanged
chunks by content hash.

**No Redis, no response cache.** One backend process, and the measured cost is dominated by
model calls that the provider cache already covers. Semantic response caching would risk serving
a price or availability answer to the wrong context; the plan defers it until evals show it is
safe.

## Measurement (`python -m app.ai.cachebench`, 2026-12-07)

A 3-turn Czech conversation: a quote for 30 shirts, "and 50?", and production time. Each config
ran once with a cold cache. Costs are estimates from the Opus 5.5 prices in settings.

| config | model calls | uncached input | cache read | cache write | output | est. cost |
|---|---|---|---|---|---|---|
| v4, no cache (M5) | 6 | 34 015 | 0 | 0 | 1 548 | $0.167 |
| v4 + cache | 6 | 18 | 24 905 | 8 967 | 1 592 | $0.082 |
| v5 + catalog + cache | 5 | 16 | 20 552 | 9 004 | 1 573 | $0.081 |

- Cost per conversation **−51 %**. All answers are the same (10 993 Kč / 17 022,50 Kč / 3–7 days).
- The catalog block saves the `get_catalog` call on the first question (6 → 5 calls). Its extra
  tokens are cached, so the cost stays flat while latency drops by one round trip (~0.7–1 s).
- Time to first token barely changes (2.9–4.0 s on a final step). It is dominated by thinking
  and output, not by reading 5k input tokens.
- Every later step reads the earlier prefix: in a turn the whole previous step is read from the
  cache; across turns only tools + system (~4.6–4.8k tokens) are read.

## Known limitation: cross-turn prefix

Knowledge excerpts are attached to the **latest** customer message only, and tool blocks of
earlier turns are not kept (history is plain text, ADR 0003). The message history therefore
changes at the previous user turn, and each new turn writes its conversation tail again
(~0.6–1.6k tokens at 1.25×). Keeping old excerpts in the history would make the tail cacheable
but would grow every request and mix stale knowledge with fresh. We accept the write cost.

## Consequences

- Traces and message meta already record `cache_read_tokens` / `cache_write_tokens`. The
  cost estimate prices reads at 0.05× and 5-minute writes at 1.25× input.
- Prompts must stay byte-stable. Any per-request value placed in the system prompt (time,
  user name) would silently disable the shared cache. Tests check that the catalog block is
  deterministic.
- The cache TTL is 5 minutes. Low traffic means the first chat after a quiet period pays the
  write (~5k tokens ≈ $0.025). A 1-hour TTL costs 2× per write and is only worth it with
  steady traffic.
