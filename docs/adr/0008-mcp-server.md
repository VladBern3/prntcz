# ADR 0008 — MCP server: a thin adapter over the tool registry

- Status: accepted
- Date: 2026-12-07

## Context

The plan asks to expose approved domain tools through FastMCP after direct tool calling works
(done in M4). The MCP server must keep identical permissions and business rules, reject
unauthorised calls and avoid duplicating logic. A public, unauthenticated MCP endpoint is not
allowed. The realistic client is the shop owner's own Claude Desktop or Claude Code: "what do 80
blue shirts with a back embroidery cost?", "is red XL in stock?".

## Decisions

**Adapter, not a second implementation** (`app/mcp/server.py`). Each MCP tool wraps one entry
of the registry prnter uses (`SHOP_TOOLS`). `run` hands the raw arguments to `Toolset.execute`,
so strict Pydantic validation (`extra="forbid"`), the role filter, the Postgres statement timeout,
ownership checks, error mapping and output bounds are the chat's own code. The JSON schema
shown to MCP clients is the same `input_schema` the model sees. Errors come back as `is_error`
results with the same `{"error", "message", "details"}` body.

**Approved subset:** `get_catalog`, `check_stock`, `calculate_quote`. The design tools need the
designer UI (the customer applies proposals there), so they stay chat-only. No tool takes a
price, a user id or a role. Annotations mark the read tools read-only. `calculate_quote` writes
a new owned quote, which is not destructive.

**Identity from the host, never from the model.** The launching host sets `MCP_USER_EMAIL`, for
example in the Claude Desktop config. At start the server looks the user up, takes the **role
from the database**, opens a fresh server-side session (quotes are owned by that user) and
writes an `mcp.session_started` audit event. A missing or unknown user stops the server. There is
no guest mode over MCP.

**Transport: local stdio only.** Nothing listens on the network, so there is no endpoint to
protect. The trust boundary is the OS account that can start the process and read `.env`.
Remote access would need Streamable HTTP with real authentication (OAuth / bearer tokens mapped
to users). That is deferred until a remote client exists.

**Logs on stderr**: stdout is the protocol channel. Each call logs the tool, ok, error code,
authz result and latency. Arguments are not logged.

## Tests

`tests/test_mcp.py` uses a real FastMCP client over the in-memory transport and checks:
- discovery: exactly the approved tools, strict schemas without price or identity fields;
- a quote matches the chat (10 993 Kč for the reference order) and is owned by the MCP user;
- tampered arguments (`unit_price`) are rejected;
- a chat-only tool cannot be called;
- the registry's role filter applies;
- the start is audited, and a missing or unknown identity refuses to start.

A manual stdio smoke run (subprocess `python -m app.mcp`) gave the same results.

## Consequences

- A new chat tool is not exposed over MCP until it is added to `MCP_TOOLS`. That is a review point.
- Rate limits are not applied on stdio: the only caller is the local owner. They become
  necessary together with a remote transport.
- No Langfuse traces for MCP calls (there is no LLM call on our side); stderr logs and the audit
  table are the record.
