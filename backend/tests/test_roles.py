"""Roles and permissions: guest, user, worker, admin, super admin; role assignment in the admin."""

import pytest
from sqlalchemy import select

from app import cli
from app.core.permissions import ASSIGNABLE, ROLE_PERMISSIONS, Permission
from app.core.security import hash_password
from app.models import AuditEvent, Role, User
from tests.test_orders import place

PASSWORD = "role-pass-1234"  # noqa: S105 - synthetic test account
USERS = "/api/v1/admin/users"


@pytest.fixture
def login(db, new_client):
    """login(role) -> (client, user): a fresh account with that role, signed in."""

    def _login(role: Role, email: str | None = None):
        user = User(
            email=email or f"{role.value}@example.com",
            password_hash=hash_password(PASSWORD),
            role=role,
        )
        db.add(user)
        db.flush()
        c = new_client()
        r = c.post("/api/v1/auth/login", json={"email": user.email, "password": PASSWORD})
        assert r.status_code == 200, r.text
        return c, user

    return _login


def test_permission_matrix_is_monotonic():
    order = [Role.GUEST, Role.USER, Role.WORKER, Role.ADMIN, Role.SUPER_ADMIN]
    for lower, higher in zip(order, order[1:], strict=False):
        assert ROLE_PERMISSIONS[lower] <= ROLE_PERMISSIONS[higher]
    assert ROLE_PERMISSIONS[Role.SUPER_ADMIN] == frozenset(Permission)
    assert Role.ADMIN not in ASSIGNABLE[Role.ADMIN]  # admins cannot make admins


def test_me_lists_permissions(login):
    worker, _ = login(Role.WORKER)
    me = worker.get("/api/v1/auth/me").json()
    assert me["role"] == "worker"
    assert me["permissions"] == ["admin.access", "orders.manage", "orders.view"]


def test_worker_handles_orders_but_nothing_else(login, guest, upload):
    worker, _ = login(Role.WORKER)
    order = place(guest, upload)
    assert worker.get("/api/v1/admin/orders").status_code == 200
    r = worker.patch(f"/api/v1/admin/orders/{order['id']}", json={"status": "confirmed"})
    assert r.status_code == 200, r.text
    for path in ("/admin/chats", "/admin/ai-metrics", "/admin/knowledge", "/admin/users"):
        assert worker.get(f"/api/v1{path}").status_code == 403, path
    assert worker.patch("/api/v1/admin/variants/1", json={"stock": 5}).status_code == 403


@pytest.mark.parametrize("role", [Role.USER, None])
def test_customers_and_guests_have_no_admin_access(role, login, guest):
    client = login(role)[0] if role else guest
    for path in ("/admin/orders", "/admin/users", "/admin/knowledge"):
        assert client.get(f"/api/v1{path}").status_code == 403


def test_admin_promotes_a_user_to_worker_and_it_applies_at_once(login, db):
    admin, admin_user = login(Role.ADMIN)
    customer, target = login(Role.USER, "anna@example.com")
    assert customer.get("/api/v1/admin/orders").status_code == 403

    data = admin.get(USERS, params={"q": "ANNA"}).json()
    assert data["total"] == 1 and data["assignable_roles"] == ["worker", "user"]
    row = data["items"][0]
    assert (row["email"], row["role"], row["manageable"]) == ("anna@example.com", "user", True)
    assert row["last_login"] is not None

    r = admin.patch(f"{USERS}/{target.id}/role", json={"role": "worker"})
    assert r.status_code == 200 and r.json()["role"] == "worker"
    assert customer.get("/api/v1/admin/orders").status_code == 200  # same session, new role
    event = db.scalar(select(AuditEvent).where(AuditEvent.action == "user.role_changed"))
    assert event.actor_user_id == admin_user.id
    assert (event.target, event.data) == (f"user:{target.id}", {"from": "user", "to": "worker"})


def test_admin_cannot_touch_admins_or_make_them(login):
    admin, me = login(Role.ADMIN)
    _, other = login(Role.ADMIN, "other-admin@example.com")
    _, boss = login(Role.SUPER_ADMIN)
    _, user = login(Role.USER)
    assert admin.patch(f"{USERS}/{user.id}/role", json={"role": "admin"}).json()["detail"] == (
        "not_allowed"
    )
    for target in (other, boss):
        r = admin.patch(f"{USERS}/{target.id}/role", json={"role": "user"})
        assert (r.status_code, r.json()["detail"]) == (403, "not_allowed")
    r = admin.patch(f"{USERS}/{me.id}/role", json={"role": "user"})
    assert (r.status_code, r.json()["detail"]) == (403, "own_role")
    rows = {u["email"]: u["manageable"] for u in admin.get(USERS).json()["items"]}
    assert rows == {
        "admin@example.com": False,
        "other-admin@example.com": False,
        "super_admin@example.com": False,
        "user@example.com": True,
    }


def test_super_admin_manages_admins_but_not_itself(login):
    boss, me = login(Role.SUPER_ADMIN)
    _, admin = login(Role.ADMIN)
    _, user = login(Role.USER)
    assert boss.get(USERS).json()["assignable_roles"] == ["super_admin", "admin", "worker", "user"]
    assert boss.patch(f"{USERS}/{user.id}/role", json={"role": "admin"}).status_code == 200
    assert boss.patch(f"{USERS}/{admin.id}/role", json={"role": "worker"}).status_code == 200
    r = boss.patch(f"{USERS}/{me.id}/role", json={"role": "admin"})
    assert (r.status_code, r.json()["detail"]) == (403, "own_role")
    assert boss.patch(f"{USERS}/{user.id}/role", json={"role": "guest"}).status_code == 422


def test_worker_cannot_assign_roles(login):
    worker, _ = login(Role.WORKER)
    _, user = login(Role.USER)
    assert worker.patch(f"{USERS}/{user.id}/role", json={"role": "worker"}).status_code == 403


def test_staff_cannot_self_erase(login):
    worker, _ = login(Role.WORKER)
    r = worker.post("/api/v1/auth/erase", json={"password": PASSWORD})
    assert r.status_code == 403


def test_cli_set_role(db, monkeypatch):
    from contextlib import contextmanager

    @contextmanager
    def same_session():
        yield db

    monkeypatch.setattr(cli, "_session_factory", lambda: same_session)
    db.add(User(email="cli@example.com", password_hash=hash_password(PASSWORD), role=Role.USER))
    db.flush()
    assert cli.main(["set-role", "CLI@example.com", "worker"]) == 0
    assert db.scalar(select(User.role).where(User.email == "cli@example.com")) is Role.WORKER
    assert cli.main(["set-role", "nobody@example.com", "admin"]) == 1
