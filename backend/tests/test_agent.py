"""Agent tools and loop: permissions, validation, limits, design proposals (FakeLLM, no network)."""

import json
from contextlib import contextmanager

import pytest
from pydantic import BaseModel, ConfigDict
from sqlalchemy import text

from app.ai.agent import STEP_LIMIT_TEXT, run_agent
from app.ai.llm import Completion, FakeLLM, FakeStep, ToolCall
from app.ai.rag.retrieval import Retrieval
from app.ai.ratelimit import chat_limiter
from app.ai.tools.base import Tool, ToolContext, ToolResult, Toolset
from app.ai.tools.shop import SHOP_TOOLS, NoInput
from app.api.chat import get_llm, get_retriever
from app.core.authz import Principal
from app.core.config import get_settings
from app.db import get_session_factory
from app.models import ChatMessage, Design, Quote, Role

QUOTE_ARGS = {
    "color_code": "black",
    "quantities": {"M": 10, "L": 20},
    "decorations": [{"area": "left_chest", "method": "embroidery"}],
}


@pytest.fixture(autouse=True)
def _reset_limiter():
    chat_limiter.reset()
    yield
    chat_limiter.reset()


@pytest.fixture
def same_session(db):
    @contextmanager
    def factory():
        yield db  # the test transaction; never closed here

    return factory


@pytest.fixture
def chat(app, same_session):
    """Returns set(fake) -> fake; wires the chat API to a FakeLLM and no retrieval."""
    app.dependency_overrides[get_session_factory] = lambda: same_session
    app.dependency_overrides[get_retriever] = lambda: lambda q: Retrieval(status="ok")

    def set_llm(fake: FakeLLM) -> FakeLLM:
        app.dependency_overrides[get_llm] = lambda: fake
        return fake

    return set_llm


def events(response) -> list[tuple[str, dict]]:
    out = []
    for block in response.text.strip().split("\n\n"):
        lines = dict(line.split(": ", 1) for line in block.splitlines())
        out.append((lines["event"], json.loads(lines["data"])))
    return out


def ask(client, text: str, design_id: str | None = None):
    conv = client.post("/api/v1/chat/sessions").json()["id"]
    body = {"content": text} | ({"design_id": design_id} if design_id else {})
    return client.post(f"/api/v1/chat/sessions/{conv}/messages", json=body), conv


def make_design(client, upload) -> dict:
    asset = upload(client)["id"]
    document = {
        "color_code": "white",
        "quantities": {"M": 5},
        "placements": [
            {
                "asset_id": asset,
                "area": "left_chest",
                "method": "print",
                "x": 0.2,
                "y": 0.2,
                "width": 0.6,
                "height": 0.6,
            }
        ],
    }
    r = client.post(
        "/api/v1/designs", json={"product_slug": "classic-tshirt", "document": document}
    )
    assert r.status_code == 201, r.text
    return r.json()


def principal_of(db, design_id) -> Principal:
    d = db.get(Design, design_id)
    return Principal(session_id=d.owner_session_id, user_id=d.owner_user_id, role=Role.GUEST)


# --- the loop over the chat API ---


def test_quote_tool_round_trip(guest, chat, db):
    fake = chat(
        FakeLLM(
            steps=[
                FakeStep(["Spočítám to."], [("calculate_quote", QUOTE_ARGS)]),
                FakeStep(["Celkem 10 993 Kč."]),
            ]
        )
    )
    r, _ = ask(guest, "Kolik stojí 30 černých triček s výšivkou na hrudi?")
    ev = events(r)
    kinds = [e for e, _ in ev]
    assert kinds == ["start", "tool", "delta", "done"]
    assert ev[1][1] == {"name": "calculate_quote", "ok": True}
    # The short note before the tool call is not shown to the customer.
    assert ev[-1][1]["text"] == "Celkem 10 993 Kč."

    # Second call: the first response is appended unchanged, then the tool result.
    _, messages, _ = fake.calls[1]
    assert messages[-2]["role"] == "assistant"
    assert messages[-2]["content"][-1]["type"] == "tool_use"
    result = messages[-1]["content"][0]
    assert result["type"] == "tool_result" and "is_error" not in result
    data = json.loads(result["content"])
    assert data["total"] == 10993.0 and data["indicative"] is True

    q = db.query(Quote).one()
    assert q.source == "assistant" and q.total_minor == 1_099_300
    meta = db.query(ChatMessage).filter_by(role="assistant").one().meta
    assert meta["steps"] == 2
    assert meta["tools"][0] | {"latency_ms": 0} == {
        "name": "calculate_quote",
        "ok": True,
        "error": None,
        "authz": "allowed",
        "latency_ms": 0,
    }


def test_long_text_before_a_tool_call_is_kept(guest, chat):
    intro = "Rozumím, " + "x" * 250
    chat(FakeLLM(steps=[FakeStep([intro], [("get_catalog", {})]), FakeStep(["Hotovo."])]))
    ev = events(ask(guest, "katalog")[0])
    assert [e for e, _ in ev] == ["start", "delta", "tool", "delta", "delta", "done"]
    assert ev[-1][1]["text"] == f"{intro}\n\nHotovo."


def test_invalid_tool_input_goes_back_as_error(guest, chat):
    tampered = QUOTE_ARGS | {"total": 1}  # the model tries to set a price
    fake = chat(FakeLLM(steps=[FakeStep([], [("calculate_quote", tampered)]), FakeStep(["OK"])]))
    ev = events(ask(guest, "cena")[0])
    assert ("tool", {"name": "calculate_quote", "ok": False}) in ev
    result = fake.calls[1][1][-1]["content"][0]
    assert result["is_error"] is True
    assert json.loads(result["content"])["error"] == "invalid_input"


def test_unknown_tool_is_denied(guest, chat, db):
    chat(FakeLLM(steps=[FakeStep([], [("set_price", {"price": 1})]), FakeStep(["Nelze."])]))
    ask(guest, "zlevni")
    meta = db.query(ChatMessage).filter_by(role="assistant").one().meta
    assert meta["tools"][0]["authz"] == "denied" and meta["tools"][0]["error"] == "not_allowed"


def test_step_limit(guest, chat, db, monkeypatch):
    monkeypatch.setattr(get_settings(), "agent_max_steps", 3)
    loop = [FakeStep([], [("get_catalog", {})]) for _ in range(10)]
    fake = chat(FakeLLM(steps=loop))
    ev = events(ask(guest, "loop")[0])
    assert len(fake.calls) == 3
    assert ev[-1][0] == "done" and ev[-1][1]["stop_reason"] == "max_steps"
    assert STEP_LIMIT_TEXT in ev[-1][1]["text"]


def test_tool_call_limit(guest, chat, db, monkeypatch):
    monkeypatch.setattr(get_settings(), "agent_max_tool_calls", 2)
    many = FakeStep([], [("get_catalog", {})] * 4)
    chat(FakeLLM(steps=[many, FakeStep(["Hotovo."])]))
    ask(guest, "many")
    tools = db.query(ChatMessage).filter_by(role="assistant").one().meta["tools"]
    assert [t["error"] for t in tools] == [None, None, "limit_reached", "limit_reached"]


def test_tools_not_run_after_refusal_or_truncation(db, same_session):
    class Cut(FakeLLM):
        def stream(self, system, messages, result, tools=None):
            yield "partial"
            result.stop_reason = "max_tokens"  # tool input may be cut off
            result.tool_calls = [ToolCall("t1", "calculate_quote", {"color_code": "bl"})]

    ran = []
    toolset = Toolset([Tool("calculate_quote", "", NoInput, lambda *a: ran.append(1))])
    ctx = ToolContext(Principal(session_id=None, user_id=None, role=Role.GUEST), same_session)
    total = Completion()
    list(run_agent(Cut(), "S", [{"role": "user", "content": "x"}], toolset, ctx, total))
    assert ran == [] and total.stop_reason == "max_tokens"


def test_step_usage_is_recorded_per_model_call(same_session):
    toolset = Toolset([Tool("ping", "", NoInput, lambda *a: ToolResult({"ok": True}))])
    ctx = ToolContext(Principal(session_id=None, user_id=None, role=Role.GUEST), same_session)
    llm = FakeLLM(steps=[FakeStep([], [("ping", {})]), FakeStep(["done"])])
    total = Completion()
    messages = [{"role": "user", "content": "x"}]
    list(run_agent(llm, ["PROMPT", "CATALOG"], messages, toolset, ctx, total))
    steps = total.extra["step_usage"]
    assert [s["tools"] for s in steps] == [["ping"], []]
    assert sum(s["input"] for s in steps) == total.input_tokens
    assert llm.calls[0][0] == "PROMPT\n\nCATALOG"  # both system blocks reach the model


# --- design proposals ---


def test_design_change_is_proposed_not_applied(guest, chat, upload, db):
    design = make_design(guest, upload)
    change = {
        "color_code": "black",
        "placements": [{"index": 0, "area": "back", "method": "embroidery"}],
    }
    chat(
        FakeLLM(
            steps=[
                FakeStep([], [("get_current_design", {})]),
                FakeStep([], [("propose_design_change", change)]),
                FakeStep(["Připravil jsem změnu, klikněte na Použít."]),
            ]
        )
    )
    r, conv = ask(guest, "Udělej černé a výšivku na záda", design["id"])
    ev = events(r)
    proposal = next(d for e, d in ev if e == "design_patch_proposed")
    assert proposal["design_id"] == design["id"] and proposal["expected_revision"] == 1
    placed = proposal["document"]["placements"][0]
    assert placed["area"] == "back" and placed["method"] == "embroidery"
    assert placed["width"] == pytest.approx(60 / 300)  # same 60 mm logo, now on the back
    assert {c["field"] for c in proposal["changes"]} == {
        "color_code",
        "placements.0.area",
        "placements.0.method",
    }
    assert db.get(Design, design["id"]).revision == 1  # nothing applied by the model

    # The customer applies it through the normal design API (validated again).
    r = guest.patch(
        f"/api/v1/designs/{design['id']}",
        json={"expected_revision": 1, "document": proposal["document"]},
    )
    assert r.status_code == 200 and r.json()["revision"] == 2

    history = guest.get(f"/api/v1/chat/sessions/{conv}/messages").json()
    assert history[1]["proposals"][0]["proposal_id"] == proposal["proposal_id"]


def test_invalid_design_change_is_rejected(guest, chat, upload, db):
    design = make_design(guest, upload)
    from app.models import PrintArea

    db.query(PrintArea).filter_by(code="back").one().methods = ["print"]
    db.flush()
    change = {"placements": [{"index": 0, "area": "back", "method": "embroidery"}]}
    fake = chat(FakeLLM(steps=[FakeStep([], [("propose_design_change", change)]), FakeStep(["X"])]))
    ev = events(ask(guest, "výšivka na záda", design["id"])[0])
    assert "design_patch_proposed" not in [e for e, _ in ev]
    err = json.loads(fake.calls[1][1][-1]["content"][0]["content"])
    assert err["error"] == "invalid"
    assert {"field": "placements.0.method", "problem": "method_not_allowed"} in err["details"]


def test_foreign_design_id_is_404_before_the_model(guest, new_client, chat, upload):
    design = make_design(guest, upload)
    other = new_client()
    other.post("/api/v1/auth/guest")
    fake = chat(FakeLLM())
    r, _ = ask(other, "změň barvu", design["id"])
    assert r.status_code == 404 and fake.calls == []


def test_design_tools_without_open_design(guest, chat):
    fake = chat(FakeLLM(steps=[FakeStep([], [("get_current_design", {})]), FakeStep(["X"])]))
    ask(guest, "můj návrh?")
    err = json.loads(fake.calls[1][1][-1]["content"][0]["content"])
    assert err["error"] == "no_design"


def test_tool_context_cannot_reach_someone_elses_design(
    guest, new_client, upload, db, same_session
):
    design = make_design(guest, upload)
    stranger = Principal(session_id=None, user_id=None, role=Role.GUEST)
    ctx = ToolContext(stranger, same_session, design_id=design["id"])
    out = SHOP_TOOLS.execute("t1", "get_current_design", {}, ctx)
    assert not out.ok and out.error == "not_found" and out.authz == "denied"


# --- toolset rules ---


class _Empty(BaseModel):
    model_config = ConfigDict(extra="forbid")


def test_role_filter_hides_and_denies(same_session):
    staff_only = Tool(
        "staff_report",
        "",
        _Empty,
        lambda *a: ToolResult({}),
        roles=frozenset({Role.ADMIN}),
    )
    toolset = Toolset([*SHOP_TOOLS.tools.values(), staff_only])
    guest = Principal(session_id=None, user_id=None, role=Role.GUEST)
    assert "staff_report" not in toolset.for_principal(guest).tools
    out = toolset.execute("t1", "staff_report", {}, ToolContext(guest, same_session))
    assert out.authz == "denied" and not out.ok


def test_tool_timeout_and_bounded_output(same_session, monkeypatch):
    monkeypatch.setattr(get_settings(), "agent_tool_timeout_ms", 50)

    def slow(ctx, db, args):
        db.execute(text("SELECT pg_sleep(1)"))
        return ToolResult({})

    toolset = Toolset(
        [
            Tool("slow", "", _Empty, slow),
            Tool("huge", "", _Empty, lambda *a: ToolResult({"x": "y" * 10_000})),
        ]
    )
    ctx = ToolContext(Principal(session_id=None, user_id=None, role=Role.GUEST), same_session)
    assert toolset.execute("t1", "slow", {}, ctx).error == "unavailable"
    assert toolset.execute("t2", "huge", {}, ctx).error == "result_too_large"


def test_tool_definitions_are_strict_schemas():
    for d in SHOP_TOOLS.definitions():
        assert d["input_schema"]["type"] == "object"
        assert d["input_schema"].get("additionalProperties") is False, d["name"]
        assert d["eager_input_streaming"] is True
    names = set(SHOP_TOOLS.tools)
    assert not names & {"set_price", "create_order", "run_sql", "fetch_url"}
