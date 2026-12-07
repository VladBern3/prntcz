import pytest
from fastapi.testclient import TestClient

from app.api.health import get_checks
from app.main import create_app


def _ok() -> None:
    return None


def _fail() -> None:
    raise ConnectionError("down")


@pytest.fixture
def make_client():
    def _make(**checks):
        app = create_app()
        app.dependency_overrides[get_checks] = lambda: checks
        return TestClient(app)

    return _make


def test_liveness(make_client):
    r = make_client().get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_ready_when_all_components_ok(make_client):
    r = make_client(database=_ok, qdrant=_ok).get("/health/ready")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "components": {"database": "ok", "qdrant": "ok"}}


def test_qdrant_outage_degrades_but_stays_ready(make_client):
    r = make_client(database=_ok, qdrant=_fail).get("/health/ready")
    assert r.status_code == 200
    assert r.json()["status"] == "degraded"
    assert r.json()["components"]["qdrant"] == "unavailable"


def test_database_outage_is_not_ready(make_client):
    r = make_client(database=_fail, qdrant=_ok).get("/health/ready")
    assert r.status_code == 503
    assert r.json()["status"] == "unavailable"


def test_error_details_are_not_leaked(make_client):
    r = make_client(database=_fail, qdrant=_fail).get("/health/ready")
    assert "down" not in r.text


def test_request_id_is_generated(make_client):
    r = make_client().get("/health")
    assert len(r.headers["X-Request-ID"]) == 32


def test_safe_request_id_is_echoed(make_client):
    r = make_client().get("/health", headers={"X-Request-ID": "abc-12345678"})
    assert r.headers["X-Request-ID"] == "abc-12345678"


def test_unsafe_request_id_is_replaced(make_client):
    r = make_client().get("/health", headers={"X-Request-ID": "<script>alert(1)</script>"})
    assert r.headers["X-Request-ID"] != "<script>alert(1)</script>"


def test_knowledge_start_up_degrades_but_stays_ready(make_client):
    r = make_client(database=_ok, qdrant=_ok, knowledge=lambda: "starting").get("/health/ready")
    assert r.status_code == 200
    assert r.json() == {
        "status": "degraded",
        "components": {"database": "ok", "qdrant": "ok", "knowledge": "starting"},
    }


def test_knowledge_check_follows_the_warm_up_state(monkeypatch):
    from app.ai.rag import warmup
    from app.api.health import check_knowledge

    for state, expected in [("starting", "starting"), ("ok", None), ("failed", "unavailable")]:
        monkeypatch.setattr(warmup.STATE, "status", state)
        assert check_knowledge() == expected
        assert "knowledge" in get_checks()
    monkeypatch.setattr(warmup.STATE, "status", "off")
    assert "knowledge" not in get_checks()
