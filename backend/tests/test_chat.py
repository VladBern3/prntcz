import json
from contextlib import contextmanager
from types import SimpleNamespace

import httpx
import pytest
from anthropic import APIConnectionError

from app.ai import prompts
from app.ai.llm import AnthropicLLM, Completion, FakeLLM, LLMError, Turn, _map_error, as_messages
from app.ai.rag.retrieval import Hit, Retrieval
from app.ai.ratelimit import chat_limiter
from app.ai.tools.shop import SHOP_TOOLS
from app.api.chat import get_llm, get_retriever
from app.core.config import get_settings
from app.db import get_session_factory
from app.models import ChatMessage, Conversation


@pytest.fixture(autouse=True)
def _reset_limiter():
    chat_limiter.reset()
    yield
    chat_limiter.reset()


@pytest.fixture
def llm(app, db):
    fake = FakeLLM()

    @contextmanager
    def same_session():
        yield db  # the test transaction; never closed here

    app.dependency_overrides[get_llm] = lambda: fake
    app.dependency_overrides[get_session_factory] = lambda: same_session
    app.dependency_overrides[get_retriever] = lambda: lambda q: Retrieval(status="ok")
    return fake


def set_llm(app, fake: FakeLLM) -> FakeLLM:
    app.dependency_overrides[get_llm] = lambda: fake
    return fake


def events(response) -> list[tuple[str, dict]]:
    out = []
    for block in response.text.strip().split("\n\n"):
        lines = dict(line.split(": ", 1) for line in block.splitlines())
        out.append((lines["event"], json.loads(lines["data"])))
    return out


def new_conv(client) -> str:
    r = client.post("/api/v1/chat/sessions")
    assert r.status_code == 201, r.text
    return r.json()["id"]


def send(client, conv_id: str, text: str):
    return client.post(f"/api/v1/chat/sessions/{conv_id}/messages", json={"content": text})


def test_requires_session(new_client):
    assert new_client().post("/api/v1/chat/sessions").status_code == 401


def test_streams_answer_and_persists(guest, llm):
    conv = new_conv(guest)
    r = send(guest, conv, "  Ahoj!  ")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/event-stream")
    ev = events(r)
    assert [e for e, _ in ev] == ["start", "delta", "delta", "done"]
    assert "".join(d["text"] for e, d in ev if e == "delta") == "Echo: Ahoj!"
    assert ev[-1][1]["text"] == "Echo: Ahoj!"

    system, history, tools = llm.calls[0]
    assert "prnter" in system and get_settings().support_email in system
    assert [t["name"] for t in tools] == list(SHOP_TOOLS.tools)
    assert len(history) == 1 and history[0]["role"] == "user"
    assert history[0]["content"].endswith("<customer_message>\nAhoj!\n</customer_message>")
    assert '<knowledge_base status="no_match">' in history[0]["content"]

    msgs = guest.get(f"/api/v1/chat/sessions/{conv}/messages").json()
    assert [(m["role"], m["content"]) for m in msgs] == [
        ("user", "Ahoj!"),
        ("assistant", "Echo: Ahoj!"),
    ]


def test_assistant_meta_recorded(guest, llm, db):
    conv = new_conv(guest)
    send(guest, conv, "hi")
    msg = db.query(ChatMessage).filter_by(role="assistant").one()
    assert msg.meta["outcome"] == "end_turn"
    assert msg.meta["model"] == "fake-llm"
    assert msg.meta["prompt"] == prompts.load("prnter").id


def test_history_alternates_and_is_bounded(guest, llm, monkeypatch):
    monkeypatch.setattr(get_settings(), "chat_history_messages", 4)
    conv = new_conv(guest)
    for i in range(4):
        send(guest, conv, f"q{i}")
    _, history, _ = llm.calls[-1]
    assert [t["role"] for t in history] == ["user", "assistant", "user"]
    assert history[0]["content"] == "q2"  # earlier turns stay plain
    assert "<customer_message>\nq3\n" in history[-1]["content"]


def test_foreign_conversation_is_404(guest, new_client, llm):
    conv = new_conv(guest)
    other = new_client()
    other.post("/api/v1/auth/guest")
    assert other.get(f"/api/v1/chat/sessions/{conv}/messages").status_code == 404
    assert send(other, conv, "hi").status_code == 404
    assert llm.calls == []


@pytest.mark.parametrize("text", ["", "   ", "\x00\x01", "x" * 2001])
def test_rejects_bad_message(guest, llm, text):
    conv = new_conv(guest)
    assert send(guest, conv, text).status_code == 422
    assert llm.calls == []


def test_rate_limited(guest, llm, monkeypatch):
    monkeypatch.setattr(get_settings(), "chat_rate_per_minute", 2)
    conv = new_conv(guest)
    assert send(guest, conv, "1").status_code == 200
    assert send(guest, conv, "2").status_code == 200
    r = send(guest, conv, "3")
    assert r.status_code == 429
    assert r.json()["detail"]["code"] == "rate_limited"
    assert int(r.headers["Retry-After"]) >= 1
    assert len(llm.calls) == 2


def test_llm_error_event_and_recovery(guest, llm, app):
    conv = new_conv(guest)
    set_llm(app, FakeLLM(error=LLMError("busy", retryable=True)))
    ev = events(send(guest, conv, "first"))
    assert ev[-1] == ("error", {"code": "busy", "retryable": True})

    ok = set_llm(app, FakeLLM())
    send(guest, conv, "second")
    # The unanswered user turn is merged so the history still alternates.
    assert "<customer_message>\nfirst\n\nsecond\n" in ok.calls[0][1][0]["content"]
    msgs = guest.get(f"/api/v1/chat/sessions/{conv}/messages").json()
    assert [m["role"] for m in msgs] == ["user", "user", "assistant"]


def test_refusal_replaces_partial_output(guest, llm, app, db):
    conv = new_conv(guest)
    set_llm(app, FakeLLM(reply=lambda _: ["partial secret"], stop_reason="refusal"))
    ev = events(send(guest, conv, "hi"))
    done = ev[-1][1]
    assert done["stop_reason"] == "refusal"
    assert "partial" not in done["text"] and get_settings().support_email in done["text"]
    stored = db.query(ChatMessage).filter_by(role="assistant").one()
    assert stored.content == done["text"]


def test_conversation_full(guest, llm, monkeypatch):
    monkeypatch.setattr(get_settings(), "chat_max_messages_per_conversation", 2)
    conv = new_conv(guest)
    send(guest, conv, "1")
    r = send(guest, conv, "2")
    assert r.status_code == 409 and r.json()["detail"]["code"] == "conversation_full"


def test_outdated_prompt_requires_new_conversation(guest, llm, db):
    conv = new_conv(guest)
    db.get(Conversation, conv).prompt_version = "prnter@v0#old"
    db.flush()
    r = send(guest, conv, "hi")
    assert r.status_code == 409 and r.json()["detail"]["code"] == "conversation_outdated"


def test_conversation_survives_sign_up(guest, llm):
    conv = new_conv(guest)
    send(guest, conv, "hi")
    r = guest.post(
        "/api/v1/auth/register", json={"email": "chat@example.com", "password": "long-pass-123"}
    )
    assert r.status_code == 201, r.text
    assert len(guest.get(f"/api/v1/chat/sessions/{conv}/messages").json()) == 2


def test_foreign_origin_blocked(guest, llm):
    conv = new_conv(guest)
    r = guest.post(
        f"/api/v1/chat/sessions/{conv}/messages",
        json={"content": "hi"},
        headers={"Origin": "https://evil.example"},
    )
    assert r.status_code == 403


# --- AnthropicLLM adapter (no network: fake SDK client) ---


class _FakeStream:
    def __init__(self, events, final):
        self._events, self._final = events, final

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def __iter__(self):
        return iter(self._events)

    def get_final_message(self):
        return self._final


def _delta(text):
    return SimpleNamespace(
        type="content_block_delta", delta=SimpleNamespace(type="text_delta", text=text)
    )


def test_anthropic_adapter_request_and_usage():
    captured = {}
    final = SimpleNamespace(
        model="claude-opus-5-5",
        stop_reason="end_turn",
        content=[SimpleNamespace(type="text", text="Ahoj!")],
        usage=SimpleNamespace(
            input_tokens=100,
            output_tokens=20,
            cache_read_input_tokens=0,
            cache_creation_input_tokens=0,
            iterations=[SimpleNamespace(type="fallback_message")],
        ),
    )

    def stream(**params):
        captured.update(params)
        return _FakeStream(
            [SimpleNamespace(type="message_start"), _delta("Ahoj"), _delta("!")], final
        )

    client = SimpleNamespace(beta=SimpleNamespace(messages=SimpleNamespace(stream=stream)))
    llm = AnthropicLLM(client=client)
    result = Completion()
    out = list(llm.stream("SYS", as_messages([Turn("user", "hi")]), result))

    assert out == ["Ahoj", "!"]
    assert captured["model"] == get_settings().llm_model
    # Prompt caching: explicit breakpoint after system (tools+system), automatic one on the tail.
    assert captured["system"] == [
        {"type": "text", "text": "SYS", "cache_control": {"type": "ephemeral"}}
    ]
    assert captured["cache_control"] == {"type": "ephemeral"}
    assert captured["messages"] == [{"role": "user", "content": "hi"}]
    assert captured["output_config"] == {"effort": get_settings().llm_effort}
    assert captured["fallbacks"] == "default"
    assert "thinking" not in captured  # Opus 5.5: thinking is always on; never send it
    assert "tools" not in captured
    assert result.input_tokens == 100 and result.output_tokens == 20
    assert result.fallback_used is True and result.first_token_ms is not None


def test_error_mapping():
    req = httpx.Request("POST", "https://api.anthropic.com/v1/messages")
    err = _map_error(APIConnectionError(request=req))
    assert err.code == "unavailable" and err.retryable


def test_disconnect_mid_answer_stores_partial(guest, llm, db):
    """Closing the turn generator (client went away) still stores the partial answer."""
    from app.api.chat import _close_when_idle
    from app.core.authz import Principal
    from app.models import Role
    from app.services import chat as chat_service

    conv_id = new_conv(guest)
    conv = db.get(Conversation, conv_id)
    principal = Principal(session_id=conv.owner_session_id, user_id=None, role=Role.GUEST)
    chat_service.add_user_message(db, conv, "hi")

    @contextmanager
    def same_session():
        yield db

    fake = FakeLLM(reply=lambda _: ["Part one. ", "Part two."])
    turn = chat_service.run_turn(
        same_session, fake, principal, conv.id, lambda q: Retrieval(status="ok"), SHOP_TOOLS
    )
    assert next(turn).type == "start"
    assert next(turn).data == {"text": "Part one. "}
    _close_when_idle(turn)

    stored = db.query(ChatMessage).filter_by(role="assistant").one()
    assert stored.content == "Part one. "
    assert stored.meta["outcome"] == "interrupted"


class _Boom(FakeLLM):
    def stream(self, system, messages, result, tools=None):
        raise RuntimeError("bug")
        yield  # pragma: no cover


def test_unexpected_failure_becomes_error_event(guest, llm, app):
    conv = new_conv(guest)
    set_llm(app, _Boom())
    ev = events(send(guest, conv, "hi"))
    assert ev[-1] == ("error", {"code": "unavailable", "retryable": False})


def test_missing_credentials_is_not_configured():
    def stream(**params):
        raise TypeError('"Could not resolve authentication method. Expected one of api_key"')

    client = SimpleNamespace(beta=SimpleNamespace(messages=SimpleNamespace(stream=stream)))
    with pytest.raises(LLMError) as exc:
        list(
            AnthropicLLM(client=client).stream(
                "S", [{"role": "user", "content": "hi"}], Completion()
            )
        )
    assert exc.value.code == "not_configured"


def test_sources_streamed_and_stored(guest, llm, app):
    hit = Hit(
        "PRNT-004#can-i-cancel-my-order",
        "PRNT-004",
        "FAQ and Customer Policies",
        "Cancellation",
        "Can I cancel my order?",
        "CONFIRMED. Before production starts.",
        "CONFIRMED",
        0.42,
    )
    app.dependency_overrides[get_retriever] = lambda: lambda q: Retrieval(hits=[hit])
    conv = new_conv(guest)
    ev = events(send(guest, conv, "Můžu zrušit objednávku?"))
    assert [e for e, _ in ev][:2] == ["start", "sources"]
    assert ev[1][1]["sources"] == [hit.source]
    assert "Before production starts." in llm.calls[0][1][-1]["content"]

    msgs = guest.get(f"/api/v1/chat/sessions/{conv}/messages").json()
    assert msgs[1]["sources"] == [hit.source] and msgs[0]["sources"] == []


def test_knowledge_unavailable_still_answers(guest, llm, app):
    app.dependency_overrides[get_retriever] = lambda: lambda q: Retrieval(status="unavailable")
    conv = new_conv(guest)
    ev = events(send(guest, conv, "hi"))
    assert ev[-1][0] == "done"
    assert 'status="unavailable"' in llm.calls[0][1][-1]["content"]


def test_system_blocks_and_cache_switch(monkeypatch):
    from app.ai.llm import _system_blocks

    blocks = _system_blocks(["PROMPT", "CATALOG"], cache=True)
    assert [b["text"] for b in blocks] == ["PROMPT", "CATALOG"]
    assert "cache_control" not in blocks[0] and blocks[1]["cache_control"]["type"] == "ephemeral"
    assert _system_blocks(["PROMPT", "CATALOG"], cache=False) == "PROMPT\n\nCATALOG"


def test_catalog_block_is_deterministic_and_has_no_prices(db):
    from app.ai.tools.shop import catalog_summary

    first, second = catalog_summary(db), catalog_summary(db)
    assert first == second  # same bytes on every request: stays in the prompt cache
    assert "left_chest (Left chest, 100x100 mm: print, embroidery)" in first
    assert "Kč" not in first and "299" not in first
