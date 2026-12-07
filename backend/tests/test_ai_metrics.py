"""Admin AI metrics endpoint (M8)."""

from app.models import ChatMessage, Conversation


def add_turn(db, conv, **meta):
    db.add(ChatMessage(conversation_id=conv.id, role="assistant", content="x", meta=meta))


def test_ai_metrics_summary(admin, db):
    a, b = Conversation(prompt_version="p"), Conversation(prompt_version="p")
    db.add_all([a, b])
    db.flush()
    base = {"model": "claude-opus-5-5", "input_tokens": 10, "output_tokens": 100}
    add_turn(
        db, a, outcome="end_turn", latency_ms=1000, first_token_ms=500, cache_read_tokens=5000,
        cache_write_tokens=0, retrieval={"status": "ok"},
        tools=[{"name": "calculate_quote", "ok": True, "authz": "allowed"}], **base,
    )  # fmt: skip
    add_turn(
        db, a, outcome="blocked", latency_ms=3000, first_token_ms=900, guard={"blocked": "secret",
        "input": ["override"]}, retrieval={"status": "unavailable"},
        tools=[{"name": "calculate_quote", "ok": False, "authz": "allowed"}], **base,
    )  # fmt: skip
    add_turn(db, b, outcome="error", latency_ms=200, **base)
    db.add(ChatMessage(conversation_id=b.id, role="user", content="customer text"))
    db.flush()

    r = admin.get("/api/v1/admin/ai-metrics?days=7")
    assert r.status_code == 200, r.text
    m = r.json()
    assert m["turns"] == 3 and m["conversations"] == 2
    assert m["outcomes"] == {"end_turn": 1, "blocked": 1, "error": 1}
    assert m["error_rate"] == round(1 / 3, 3)
    assert m["latency_ms"] == {"p50": 1000, "p95": 3000}
    assert m["guard"] == {"blocked": 1, "input_flagged": 1}
    assert m["tools"]["calculate_quote"] == {"calls": 2, "errors": 1, "denied": 0}
    assert m["retrieval"] == {"ok": 1, "unavailable": 1, "none": 1}
    assert m["cache_read_share"] > 0.9 and m["cost_usd"]["total"] > 0
    assert "customer text" not in r.text


def test_ai_metrics_is_admin_only(guest):
    assert guest.get("/api/v1/admin/ai-metrics").status_code in (401, 403)
