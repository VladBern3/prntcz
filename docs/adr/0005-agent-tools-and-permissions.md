# ADR 0005 — prnter tools, agent loop and permissions

- Status: accepted
- Date: 2026-12-07

## Context

M4 lets prnter work with live shop data: real prices, stock and the customer's design. The plan's
rules: identity from the verified session only, authorization in services (not prompts), strict
tool schemas, bounded execution, explicit approval for consequential actions, no price mutation.
Owner decisions (2026-12-07): a **demo price list** until real prices exist, design changes are
applied **only after the customer clicks Apply**, quotes are valid **30 days**.

## Decisions

**Own agent loop** (`app/ai/agent.py`) on the Messages API instead of the SDK's tool runner: we
need per-call authorization, UI events, tracing and hard limits between steps. Per turn: at most
`AGENT_MAX_STEPS` (6) model calls, `AGENT_MAX_TOOL_CALLS` (10) tool runs and no new step after
`AGENT_TURN_TIMEOUT_S` (90 s); hitting a limit ends the answer with a fixed message and
`stop_reason = max_steps`. Tools run only when a response ended with `tool_use` — never after
`refusal` or `max_tokens` (cut-off input). Each response's content (thinking + tool_use blocks)
is appended unchanged, then all tool results in one user message; across turns history stays
plain text, so Opus 5.5's append-only check holds. `tool_choice` stays `auto` (Opus 5.5 rejects
forced tool use).

**Tools are thin adapters over domain services** (`app/ai/tools/shop.py`):

| Tool | Service | Effect |
|---|---|---|
| `get_catalog` | catalog | read: colors, sizes, areas, allowed methods (no prices, no stock counts) |
| `check_stock` | pricing | read: in stock yes/no per size |
| `calculate_quote` | pricing | **write**: saves an owned, immutable quote snapshot |
| `get_current_design` | designs | read: the design open in the designer |
| `propose_design_change` | designs | read + validate; returns a *proposal*, changes nothing |

The same services back `POST /quotes`, `GET /quotes/{id}`, `POST /stock` and the design API, and
will back MCP in M7 — no business logic in tools.

**One execution gate** (`Toolset.execute`): role filter (the model is only told about tools its
caller's role allows; unknown or hidden tools → `not_allowed`, traced as denied), Pydantic
validation with `extra="forbid"` (a model-supplied `price` or `total` is rejected), Postgres
`statement_timeout` (3 s) per tool, mapped errors (`invalid`, `not_found`, `no_design`,
`revision_conflict`, `unavailable`, ...) returned as `is_error` tool results the model explains,
results bounded to 4000 chars. Writes are never retried automatically. Tool inputs stream with
`eager_input_streaming` and are validated by us, as the API then does not buffer them.

**Identity and ownership.** `ToolContext.principal` comes from the session cookie; tools take
no user ids. The open design's id comes from the client, but the chat API checks ownership before
the model runs (404) and `designs.get_design` checks it again inside the tool. Quotes are owned
like designs and move to the account on sign-in.

**Prices.** `services/pricing.py` is the only price source: (base + decoration per area/method)
× quantity − tier discount (10/25/50/100 items: 5/10/15/20 % on items) + one-time embroidery
setup per embroidered area. Integer haléře; discounts round half up. Each quote stores inputs,
the full breakdown, the price list id (`PRICE_LIST=demo-2026-12`) and `expires_at`
(`QUOTE_TTL_DAYS=30`). Quotes from a `demo*` list are flagged `indicative`, and prnter says so.

**Design changes need the customer's click.** `propose_design_change` builds the new document
(allowlisted fields only: color, quantities, a placement's area or method; moving a logo keeps
its physical size, shrunk to fit and centered), validates it with the same rules as manual
edits, and emits an SSE `design_patch_proposed` event. The widget shows the changes; "Použít /
Apply" sends the document through `PATCH /designs/{id}` with the expected revision (a newer
revision → "outdated"; unsaved designer edits → blocked), and "Undo" patches the previous
document back. Proposals are stored with the assistant message, so they survive a reload.

**Text before tool calls.** With low effort the model sometimes writes a note to itself before a
tool call ("Need catalog for color code."). The prompt asks it not to, and the loop holds each
step's first 200 characters until the step ends: a short note before a tool call is dropped,
anything longer or any final answer is shown (< 1 s extra before the answer starts streaming).

**Tracing.** Each tool call is a `tool.<name>` child observation of the turn's generation with
masked input/output, ok/error, authz decision and latency; message meta stores the same plus the
number of steps and the proposals.

## Consequences

- Prices in the demo list are placeholders: `docs/milestones.md` lists replacing them as an
  owner decision. Changing the list = migration or admin update + new `PRICE_LIST` id.
- The model often calls `get_catalog` first to map words to codes (an extra step, ~1–2 s). M6
  can put the catalog summary into the cached prompt prefix; measured there.
- Orders, order status and checkout remain outside the assistant until the order milestone.
