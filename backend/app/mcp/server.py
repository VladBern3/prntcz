"""MCP adapter (FastMCP) over the same tool registry prnter uses.

No business logic here. Each MCP tool is a thin wrapper around `Toolset.execute`, so schemas,
role filtering, validation, DB timeouts, ownership checks and error mapping are exactly the
chat's. MCP is a protocol adapter, not an authorization boundary (plan 6.3):

- identity comes from the trusted host (the server config, `MCP_USER_EMAIL`), never from a
  tool argument;
- only an approved subset is exposed: read-only catalog and stock, plus quotes (an owned record,
  harmless to repeat). Design tools need the designer UI and are not exposed;
- local stdio only. There is no network endpoint, so there is no unauthenticated public MCP.
"""

import json
import logging
import uuid
from typing import Any

import anyio
from fastmcp import FastMCP
from fastmcp.tools import Tool as McpTool
from fastmcp.tools import ToolResult as McpResult
from mcp.types import ToolAnnotations
from pydantic import PrivateAttr
from sqlalchemy import select

from app.ai.tools.base import ToolContext, Toolset
from app.ai.tools.shop import SHOP_TOOLS
from app.core.authz import Principal
from app.db import get_session_factory
from app.models import AuditEvent, User
from app.services.identity import create_session

log = logging.getLogger(__name__)

# The approved subset. Anything else in the registry stays chat-only.
MCP_TOOLS = ("get_catalog", "check_stock", "calculate_quote")

INSTRUCTIONS = """Tools of PRNT.CZ, a Czech shop for printed and embroidered t-shirts.
Prices come only from calculate_quote (CZK incl. VAT, delivery excluded); never estimate them.
Codes for colors, sizes and print areas come from get_catalog."""


class IdentityError(Exception):
    """The configured MCP identity cannot be used (missing or unknown user)."""


class _DomainTool(McpTool):
    """One registry tool. `run` hands the raw arguments to `Toolset.execute`, which validates
    them against the same strict Pydantic model the chat uses."""

    _toolset: Toolset = PrivateAttr()
    _ctx: ToolContext = PrivateAttr()

    async def run(self, arguments: dict[str, Any]) -> McpResult:
        call_id = f"mcp_{uuid.uuid4().hex[:12]}"
        # The registry is synchronous (SQLAlchemy sessions); keep the event loop free.
        out = await anyio.to_thread.run_sync(
            self._toolset.execute, call_id, self.name, arguments, self._ctx
        )
        log.info(
            "mcp tool %s ok=%s error=%s authz=%s %dms",
            self.name, out.ok, out.error, out.authz, out.latency_ms,
        )  # fmt: skip
        return McpResult(
            content=out.content, structured_content=_json(out.content), is_error=not out.ok
        )


def _json(content: str) -> dict | None:
    try:
        data = json.loads(content)
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def build_server(
    principal: Principal, session_factory=None, toolset: Toolset = SHOP_TOOLS
) -> FastMCP:
    """A server bound to one verified principal. Tools the role may not use are not listed."""
    ctx = ToolContext(principal, session_factory or get_session_factory())
    allowed = toolset.for_principal(principal)
    exposed = Toolset([t for name, t in allowed.tools.items() if name in MCP_TOOLS])
    server = FastMCP("prnt-shop", instructions=INSTRUCTIONS)
    for tool in exposed.tools.values():
        d = tool.definition()
        mcp_tool = _DomainTool(
            name=tool.name,
            description=tool.description,
            parameters=d["input_schema"],
            annotations=ToolAnnotations(
                read_only_hint=not tool.writes,
                destructive_hint=False,  # a quote is a new owned record; nothing is overwritten
                idempotent_hint=not tool.writes,
                open_world_hint=False,
            ),
        )
        mcp_tool._toolset, mcp_tool._ctx = exposed, ctx
        server.add_tool(mcp_tool)
    return server


def principal_for(email: str | None, session_factory=None) -> Principal:
    """Resolve the host-configured identity to a fresh server-side session for this process.

    An existing user is required: MCP never runs as an anonymous guest. The role comes from the
    database, not from the caller. Every start is audited."""
    if not email:
        raise IdentityError("Set MCP_USER_EMAIL to the account the MCP server acts for.")
    factory = session_factory or get_session_factory()
    with factory() as db:
        user = db.scalar(select(User).where(User.email == email.strip().lower()))
        if user is None:
            raise IdentityError("MCP_USER_EMAIL does not match a registered user.")
        session, _token = create_session(db, user)  # token unused: no cookie on stdio
        db.add(
            AuditEvent(
                actor_user_id=user.id,
                action="mcp.session_started",
                target=f"auth_session:{session.id}",
                data={"transport": "stdio", "tools": list(MCP_TOOLS)},
            )
        )
        db.commit()
        return Principal(session_id=session.id, user_id=user.id, role=user.role)
