"""Admin-only operations views (M8)."""

from typing import Annotated

from fastapi import APIRouter, Query

from app.api.deps import DB, AdminPrincipal
from app.services import ai_metrics

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/ai-metrics")
def get_ai_metrics(db: DB, _: AdminPrincipal, days: Annotated[int, Query(ge=1, le=90)] = 7) -> dict:
    """prnter health and cost summary over the last `days` (from stored turn metadata)."""
    return ai_metrics.summary(db, days)
