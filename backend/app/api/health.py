"""Liveness and readiness endpoints.

Readiness policy (see docs/adr/0001-stack.md):
- PostgreSQL is critical: if it is down, the API is not ready (503).
- Qdrant is optional: if it is down, the API stays ready but reports "degraded",
  because the storefront must keep working without the assistant's knowledge base.
"""

from collections.abc import Callable
from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from qdrant_client import QdrantClient
from sqlalchemy import text

from app.core.config import get_settings
from app.db import get_engine

router = APIRouter(tags=["health"])

Check = Callable[[], None]
CRITICAL = frozenset({"database"})


def check_database() -> None:
    with get_engine().connect() as conn:
        conn.execute(text("SELECT 1"))


def check_qdrant() -> None:
    s = get_settings()
    client = QdrantClient(
        url=s.qdrant_url,
        api_key=s.qdrant_api_key.get_secret_value() if s.qdrant_api_key else None,
        timeout=int(s.health_check_timeout_s) or 1,
    )
    try:
        client.get_collections()
    finally:
        client.close()


def get_checks() -> dict[str, Check]:
    return {"database": check_database, "qdrant": check_qdrant}


@router.get("/health")
def liveness() -> dict[str, str]:
    return {"status": "ok", "version": get_settings().app_version}


@router.get("/health/ready")
def readiness(response: Response, checks: Annotated[dict[str, Check], Depends(get_checks)]) -> dict:
    components: dict[str, str] = {}
    for name, check in checks.items():
        try:
            check()
            components[name] = "ok"
        except Exception:  # noqa: BLE001 - any failure means "unavailable"; details go to logs
            components[name] = "unavailable"

    failed = {n for n, state in components.items() if state != "ok"}
    if failed & CRITICAL:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        overall = "unavailable"
    elif failed:
        overall = "degraded"
    else:
        overall = "ok"
    return {"status": overall, "components": components}
