"""MCP contract and security tests through a real FastMCP client (in-memory transport)."""

import asyncio
from contextlib import contextmanager

import pytest
from fastmcp import Client
from sqlalchemy import select

from app.ai.tools.base import EVERYONE, Tool, ToolResult, Toolset
from app.ai.tools.shop import SHOP_TOOLS, NoInput
from app.core.authz import Principal
from app.mcp.server import MCP_TOOLS, IdentityError, build_server, principal_for
from app.models import AuditEvent, Quote, Role, User
from app.services.identity import hash_password


@pytest.fixture
def same_session(db):
    @contextmanager
    def factory():
        yield db

    return factory


@pytest.fixture
def owner(db, same_session) -> Principal:
    db.add(User(email="owner@example.com", password_hash=hash_password("x" * 12), role=Role.ADMIN))
    db.flush()
    return principal_for(" Owner@Example.com ", same_session)


def call(server, fn):
    async def run():
        async with Client(server) as client:
            return await fn(client)

    return asyncio.run(run())


QUOTE = {
    "color_code": "black",
    "quantities": {"M": 10, "L": 20},
    "decorations": [{"area": "left_chest", "method": "embroidery"}],
}


def test_discovery_lists_only_approved_tools_with_strict_schemas(owner, same_session):
    tools = call(build_server(owner, same_session), lambda c: c.list_tools())
    by_name = {t.name: t for t in tools}
    assert set(by_name) == set(MCP_TOOLS)  # no design tools, nothing admin-only
    quote = by_name["calculate_quote"]
    assert quote.inputSchema["additionalProperties"] is False
    assert not {"price", "unit_price", "total", "user_id", "role"} & set(
        quote.inputSchema["properties"]
    )
    assert by_name["get_catalog"].annotations.readOnlyHint is True
    assert quote.annotations.readOnlyHint is False


def test_quote_through_mcp_matches_the_chat_tool_and_is_owned(owner, same_session, db):
    r = call(build_server(owner, same_session), lambda c: c.call_tool("calculate_quote", QUOTE))
    assert not r.is_error
    assert r.structured_content["total"] == 10993.0  # same demo price list as the chat
    quote = db.get(Quote, r.structured_content["quote_id"])
    assert quote.owner_user_id == owner.user_id and quote.source == "assistant"


def test_invalid_and_injected_arguments_are_rejected(owner, same_session):
    server = build_server(owner, same_session)
    bad = {**QUOTE, "unit_price": 1}  # price tampering: not in the schema
    r = call(server, lambda c: c.call_tool("calculate_quote", bad, raise_on_error=False))
    assert r.is_error
    text = r.content[0].text
    assert "invalid_input" in text or "unit_price" in text


def test_tool_not_exposed_cannot_be_called(owner, same_session):
    server = build_server(owner, same_session)
    r = call(
        server,
        lambda c: c.call_tool("propose_design_change", {"color_code": "red"}, raise_on_error=False),
    )
    assert r.is_error


def test_role_filter_is_the_registry_one(db, same_session):
    db.add(User(email="c@example.com", password_hash=hash_password("x" * 12), role=Role.CUSTOMER))
    db.flush()
    customer = principal_for("c@example.com", same_session)
    admin_only = Tool(
        "get_catalog", "", NoInput, lambda *a: ToolResult({}), roles=frozenset({Role.ADMIN})
    )
    others = [t for t in SHOP_TOOLS.tools.values() if t.name != "get_catalog"]
    assert all(t.roles == EVERYONE for t in others)
    toolset = Toolset([admin_only, *others])
    names = {
        t.name
        for t in call(build_server(customer, same_session, toolset), lambda c: c.list_tools())
    }
    assert "get_catalog" not in names and "check_stock" in names


def test_identity_comes_from_config_and_is_audited(owner, db):
    assert owner.role is Role.ADMIN and owner.user_id is not None
    event = db.scalar(select(AuditEvent).where(AuditEvent.action == "mcp.session_started"))
    assert event.actor_user_id == owner.user_id


@pytest.mark.parametrize("email", [None, "", "nobody@example.com"])
def test_unknown_or_missing_identity_refuses_to_start(email, same_session):
    with pytest.raises(IdentityError):
        principal_for(email, same_session)
