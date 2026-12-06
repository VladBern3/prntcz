"""Integration tests against real Postgres and Qdrant.

Run with: docker compose up -d postgres qdrant && uv run pytest -m integration
"""

import pytest
from fastapi.testclient import TestClient

from app.main import create_app

pytestmark = pytest.mark.integration


def test_ready_against_real_services():
    r = TestClient(create_app()).get("/health/ready")
    assert r.status_code == 200, r.text
    assert r.json() == {"status": "ok", "components": {"database": "ok", "qdrant": "ok"}}
