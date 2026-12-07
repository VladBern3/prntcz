"""Admin review of prnter conversations (M12)."""

import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import select

from app.models import AuditEvent, ChatMessage, Conversation, Order
from tests.test_orders import place

TURN = {
    "model": "claude-opus-5-5",
    "input_tokens": 1000,
    "output_tokens": 200,
    "prompt": "prnter@v6",
}


def chat(db, owner_session_id=None, owner_user_id=None, turns=(), question="Máte fialová trička?"):
    conv = Conversation(
        prompt_version="prnter@v6", owner_session_id=owner_session_id, owner_user_id=owner_user_id
    )
    db.add(conv)
    db.flush()
    db.add(ChatMessage(conversation_id=conv.id, role="user", content=question))
    for meta in turns:
        db.add(ChatMessage(conversation_id=conv.id, role="assistant", content="Odpověď", meta=meta))
    db.flush()
    return conv


def test_list_shows_cost_flags_and_the_customers_orders(guest, upload, admin, db):
    order = place(guest, upload)
    owner = db.scalar(select(Order.owner_session_id).where(Order.number == order["number"]))
    ordered = chat(
        db,
        owner_session_id=owner,
        turns=[
            {**TURN, "outcome": "end_turn", "tools": [{"name": "calculate_quote", "ok": True}]},
            {**TURN, "outcome": "error", "error": "unavailable"},
        ],
    )
    small = {**TURN, "input_tokens": 10, "output_tokens": 5, "outcome": "end_turn"}
    cheap = chat(db, turns=[small], question="Kolik stojí výšivka?")

    r = admin.get("/api/v1/admin/chats?days=7&sort=cost")
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["totals"]["conversations"] == 2 and body["totals"]["turns"] == 3
    assert body["totals"]["cost_usd"] > 0
    first, second = body["items"]
    assert first["id"] == str(ordered.id) and second["id"] == str(cheap.id)  # most expensive first
    assert first["orders"] == [order["number"]] and second["orders"] == []
    assert first["errors"] == 1 and first["tool_calls"] == 1 and first["turns"] == 2
    assert first["customer"] is None  # guest
    assert first["first_question"] == "Máte fialová trička?"

    assert [i["id"] for i in admin.get("/api/v1/admin/chats?flag=ordered").json()["items"]] == [
        str(ordered.id)
    ]
    assert admin.get("/api/v1/admin/chats?flag=errors").json()["items"][0]["id"] == str(ordered.id)
    found = admin.get(f"/api/v1/admin/chats?q=%23{order['number']}").json()["items"]
    assert [i["id"] for i in found] == [str(ordered.id)]
    assert [i["id"] for i in admin.get("/api/v1/admin/chats?q=výšivka").json()["items"]] == [
        str(cheap.id)
    ]


def test_old_conversations_are_outside_the_period(admin, db):
    old = chat(db, turns=[{**TURN, "outcome": "end_turn"}])
    for m in db.scalars(select(ChatMessage).where(ChatMessage.conversation_id == old.id)):
        m.created_at = datetime.now(UTC) - timedelta(days=30)
    db.flush()
    assert admin.get("/api/v1/admin/chats?days=7").json()["items"] == []
    assert len(admin.get("/api/v1/admin/chats?days=90").json()["items"]) == 1


def test_detail_has_traces_and_orders_and_is_audited(guest, upload, admin, db):
    order = place(guest, upload)
    owner = db.scalar(select(Order.owner_session_id).where(Order.number == order["number"]))
    conv = chat(
        db,
        owner_session_id=owner,
        turns=[
            {
                **TURN,
                "outcome": "end_turn",
                "cache_read_tokens": 5000,
                "latency_ms": 1800,
                "tools": [{"name": "check_stock", "ok": False, "error": "invalid"}],
                "retrieval": {"status": "ok", "chunks": [{"id": "PRNT-002#3", "score": 0.71}]},
                "sources": [{"id": "PRNT-002", "title": "Tisk", "question": "Formáty?"}],
                "guard": {"input": ["override"], "blocked": None, "flags": []},
                "trace_id": "t-123",
            }
        ],
    )

    r = admin.get(f"/api/v1/admin/chats/{conv.id}")
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["prompt_version"] == "prnter@v6"
    assert [m["role"] for m in d["messages"]] == ["user", "assistant"]
    assert d["messages"][0]["trace"] is None
    t = d["messages"][1]["trace"]
    assert t["cost_usd"] > 0 and t["cache_read_tokens"] == 5000 and t["latency_ms"] == 1800
    assert t["tools"][0]["name"] == "check_stock" and t["tools"][0]["ok"] is False
    assert t["retrieval"]["status"] == "ok" and t["sources"][0]["id"] == "PRNT-002"
    assert t["trace_id"] == "t-123"
    assert [o["number"] for o in d["orders"]] == [order["number"]]
    audit = db.scalar(select(AuditEvent).where(AuditEvent.action == "chat.viewed"))
    assert audit is not None and audit.target == f"conversation:{conv.id}"


def test_unknown_conversation_404(admin):
    assert admin.get(f"/api/v1/admin/chats/{uuid.uuid4()}").status_code == 404


def test_chats_are_admin_only(guest, db, new_client):
    conv = chat(db)
    for client in (guest, new_client()):
        assert client.get("/api/v1/admin/chats").status_code in (401, 403)
        assert client.get(f"/api/v1/admin/chats/{conv.id}").status_code in (401, 403)
