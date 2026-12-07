"""Retention purge and "delete my data" (M8)."""

from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select

from app.models import (
    Asset,
    AuditEvent,
    AuthSession,
    ChatMessage,
    Conversation,
    Design,
    Feedback,
    Quote,
    Role,
    User,
)
from app.services import retention
from app.services.identity import hash_password

NOW = datetime.now(UTC)


class FakeStorage:
    def __init__(self):
        self.deleted: list[str] = []

    def delete(self, key: str) -> None:
        self.deleted.append(key)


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
    quote = client.post(
        "/api/v1/quotes",
        json={"color_code": "white", "quantities": {"M": 5}, "design_id": r.json()["id"]},
    )
    assert quote.status_code in (200, 201), quote.text
    return r.json()


def count(db, model) -> int:
    return db.scalar(select(func.count()).select_from(model))


def test_expired_guest_content_is_purged_with_files(guest, upload, db):
    make_design(guest, upload)
    before = {m: count(db, m) for m in (Asset, Design, Quote, AuthSession)}

    dry = retention.purge(db, now=NOW + timedelta(days=8), dry_run=True)
    assert dry["designs"] >= 1 and dry["assets"] >= 1 and dry["quotes"] >= 1
    assert {m: count(db, m) for m in before} == before  # dry run deletes nothing

    storage = FakeStorage()
    counts = retention.purge(db, now=NOW + timedelta(days=8), storage=storage)
    assert counts["auth_sessions"] >= 1
    assert count(db, Design) == 0 and count(db, Asset) == 0 and count(db, Quote) == 0
    assert len(storage.deleted) == dry["assets"]
    assert db.scalar(select(AuditEvent).where(AuditEvent.action == "retention.purge"))


def test_live_guest_and_user_content_stay(guest, upload, db, new_client):
    make_design(guest, upload)
    retention.purge(db, now=NOW + timedelta(days=1), storage=FakeStorage())
    assert count(db, Design) == 1  # the guest session is still valid

    user = new_client()
    r = user.post("/api/v1/auth/register", json={"email": "u@example.com", "password": "x" * 12})
    assert r.status_code == 201
    make_design(user, upload)
    retention.purge(db, now=NOW + timedelta(days=40), storage=FakeStorage())
    owned = db.scalars(select(Design)).all()
    assert len(owned) == 1 and owned[0].owner_user_id is not None  # sessions expired, data kept


def test_inactive_conversations_old_quotes_and_feedback(db):
    old, recent = Conversation(prompt_version="p"), Conversation(prompt_version="p")
    db.add_all([old, recent])
    db.flush()
    db.add_all(
        [
            ChatMessage(
                conversation_id=old.id,
                role="user",
                content="x",
                created_at=NOW - timedelta(days=91),
            ),
            ChatMessage(
                conversation_id=recent.id,
                role="user",
                content="x",
                created_at=NOW - timedelta(days=89),
            ),
            Feedback(
                name="A", email="a@example.com", message="m", created_at=NOW - timedelta(days=366)
            ),
            Feedback(
                name="B", email="b@example.com", message="m", created_at=NOW - timedelta(days=10)
            ),
        ]
    )
    # Owned by a user so only the age rules apply.
    u = User(email="o@example.com", password_hash=hash_password("x" * 12), role=Role.CUSTOMER)
    db.add(u)
    db.flush()
    old.owner_user_id = recent.owner_user_id = u.id
    db.flush()

    counts = retention.purge(db, now=NOW, storage=FakeStorage())
    assert counts["conversations"] == 1 and counts["feedback"] == 1
    assert [c.id for c in db.scalars(select(Conversation))] == [recent.id]
    assert [f.name for f in db.scalars(select(Feedback))] == ["B"]


def test_guest_can_erase_everything(guest, upload, db):
    make_design(guest, upload)
    guest.post(
        "/api/v1/feedback",
        json={"name": "Jan", "email": "jan@example.com", "message": "Dobrý den, prosím o nabídku."},
    )
    r = guest.post("/api/v1/auth/erase", json={})
    assert r.status_code == 200, r.text
    deleted = r.json()["deleted"]
    assert deleted["designs"] == 1 and deleted["assets"] == 1 and deleted["feedback"] == 1
    assert count(db, Design) == 0 and count(db, Feedback) == 0
    assert guest.get("/api/v1/auth/me").status_code == 401  # session gone, cookie cleared
    event = db.scalar(select(AuditEvent).where(AuditEvent.action == "data.erased"))
    assert event.target == "guest" and "jan" not in str(event.data)


def test_customer_erase_needs_password_and_removes_account(new_client, upload, db):
    c = new_client()
    c.post("/api/v1/auth/register", json={"email": "del@example.com", "password": "x" * 12})
    make_design(c, upload)
    assert c.post("/api/v1/auth/erase", json={"password": "wrong-password"}).status_code == 401
    assert count(db, Design) == 1

    r = c.post("/api/v1/auth/erase", json={"password": "x" * 12})
    assert r.status_code == 200 and r.json()["deleted"]["users"] == 1
    assert db.scalar(select(User).where(User.email == "del@example.com")) is None
    assert count(db, Design) == 0 and count(db, Quote) == 0


def test_admin_cannot_self_erase(admin):
    r = admin.post("/api/v1/auth/erase", json={"password": "admin-pass-123"})
    assert r.status_code == 403


def test_operator_can_erase_a_customer(new_client, upload, db, monkeypatch):
    from contextlib import contextmanager

    from app import cli

    @contextmanager
    def same():
        yield db

    monkeypatch.setattr(cli, "_session_factory", lambda: same)
    c = new_client()
    c.post("/api/v1/auth/register", json={"email": "gone@example.com", "password": "x" * 12})
    make_design(c, upload)
    assert cli.main(["erase-user", "Gone@example.com"]) == 0
    assert db.scalar(select(User).where(User.email == "gone@example.com")) is None
    assert cli.main(["erase-user", "nobody@example.com"]) == 1
