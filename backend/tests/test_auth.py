from sqlalchemy import select

from app.models import AuthSession

CREDS = {"email": "Alice@Example.com", "password": "correct-horse-1"}


def test_guest_session_is_created_once(new_client):
    c = new_client()
    r = c.post("/api/v1/auth/guest")
    assert r.status_code == 200 and r.json()["role"] == "guest"
    cookie = r.cookies["prnt_session"]
    assert len(cookie) >= 40
    # Idempotent: the same session is reused.
    r2 = c.post("/api/v1/auth/guest")
    assert r2.json()["role"] == "guest" and "prnt_session" not in r2.cookies


def test_session_cookie_flags(new_client):
    r = new_client().post("/api/v1/auth/guest")
    header = r.headers["set-cookie"].lower()
    assert "httponly" in header and "samesite=lax" in header


def test_only_token_hash_is_stored(db, new_client):
    token = new_client().post("/api/v1/auth/guest").cookies["prnt_session"]
    hashes = db.scalars(select(AuthSession.token_hash)).all()
    assert token not in hashes


def test_me_requires_session(new_client):
    assert new_client().get("/api/v1/auth/me").status_code == 401


def test_forged_cookie_is_rejected(new_client):
    c = new_client()
    c.cookies.set("prnt_session", "forged-token-value-that-does-not-exist")
    assert c.get("/api/v1/auth/me").status_code == 401


def test_register_rotates_token_and_keeps_guest_designs(guest, upload):
    asset = upload()
    design = guest.post(
        "/api/v1/designs",
        json={"product_slug": "classic-tshirt", "document": {"color_code": "black"}},
    ).json()
    old_token = guest.cookies["prnt_session"]

    r = guest.post("/api/v1/auth/register", json=CREDS)
    assert r.status_code == 201
    assert r.json() == {"role": "user", "email": "alice@example.com", "permissions": []}
    assert guest.cookies["prnt_session"] != old_token

    assert guest.get(f"/api/v1/designs/{design['id']}").status_code == 200
    assert guest.get(f"/api/v1/assets/{asset['id']}/content").status_code == 200


def test_old_token_is_invalid_after_rotation(guest, new_client):
    old_token = guest.cookies["prnt_session"]
    guest.post("/api/v1/auth/register", json=CREDS)
    attacker = new_client()
    attacker.cookies.set("prnt_session", old_token)
    assert attacker.get("/api/v1/auth/me").status_code == 401


def test_duplicate_email(new_client):
    assert new_client().post("/api/v1/auth/register", json=CREDS).status_code == 201
    assert new_client().post("/api/v1/auth/register", json=CREDS).status_code == 409


def test_login_and_logout(new_client):
    new_client().post("/api/v1/auth/register", json=CREDS)
    c = new_client()
    assert (
        c.post("/api/v1/auth/login", json={**CREDS, "password": "wrong-password"}).status_code
        == 401
    )
    assert c.post("/api/v1/auth/login", json=CREDS).json()["role"] == "user"
    assert c.post("/api/v1/auth/logout").status_code == 204
    assert c.get("/api/v1/auth/me").status_code == 401


def test_unknown_email_and_wrong_password_look_the_same(new_client):
    new_client().post("/api/v1/auth/register", json=CREDS)
    a = new_client().post(
        "/api/v1/auth/login", json={"email": "nobody@example.com", "password": "x" * 10}
    )
    b = new_client().post("/api/v1/auth/login", json={**CREDS, "password": "x" * 10})
    assert a.status_code == b.status_code == 401
    assert a.json() == b.json()


def test_register_cannot_set_role(new_client):
    r = new_client().post("/api/v1/auth/register", json={**CREDS, "role": "admin"})
    assert r.status_code in (201, 422)
    if r.status_code == 201:
        assert r.json()["role"] == "user"


def test_short_password_rejected(new_client):
    r = new_client().post("/api/v1/auth/register", json={**CREDS, "password": "short"})
    assert r.status_code == 422


def test_cross_origin_mutation_is_blocked(guest):
    r = guest.post(
        "/api/v1/designs",
        json={"product_slug": "classic-tshirt", "document": {"color_code": "black"}},
        headers={"Origin": "https://evil.example"},
    )
    assert r.status_code == 403


def test_allowed_origin_passes(guest):
    r = guest.post(
        "/api/v1/designs",
        json={"product_slug": "classic-tshirt", "document": {"color_code": "black"}},
        headers={"Origin": "http://localhost:5173"},
    )
    assert r.status_code == 201
