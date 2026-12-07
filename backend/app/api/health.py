"""Liveness and readiness endpoints.

Readiness policy (see docs/adr/0001-stack.md):
- PostgreSQL is critical: if it is down, the API is not ready (503).
- Qdrant is optional: if it is down, the API stays ready but reports "degraded",
  because the storefront must keep working without the assistant's knowledge base.
- Knowledge start-up (model load + sync, in the background since M8) reports "starting" until
  done; also "degraded", never 503.

A check returns None when healthy or a state name; raising means "unavailable".
"""

from collections.abc import Callable
from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from qdrant_client import QdrantClient
from sqlalchemy import text

from app.ai.rag import warmup
from app.core.config import get_settings
from app.db import get_engine

router = APIRouter(tags=["health"])

Check = Callable[[], str | None]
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


def check_knowledge() -> str | None:
    state = warmup.STATE.status
    return None if state == "ok" else "starting" if state == "starting" else "unavailable"


def get_checks() -> dict[str, Check]:
    checks: dict[str, Check] = {"database": check_database, "qdrant": check_qdrant}
    if warmup.STATE.status != "off":
        checks["knowledge"] = check_knowledge
    return checks


@router.get("/health")
def liveness() -> dict[str, str]:
    return {"status": "ok", "version": get_settings().app_version}


@router.get("/health/ready")
def readiness(response: Response, checks: Annotated[dict[str, Check], Depends(get_checks)]) -> dict:
    components: dict[str, str] = {}
    for name, check in checks.items():
        try:
            components[name] = check() or "ok"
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
