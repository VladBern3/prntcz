"""Admin-only operations views (M8) and the prnter conversation review (M12)."""

import uuid
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status

from app.api.deps import DB, ChatsViewer, MetricsViewer
from app.schemas.admin_chats import ChatDetail, ChatFlag, ChatList, ChatSort
from app.services import admin_chats, ai_metrics

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/ai-metrics")
def get_ai_metrics(db: DB, _: MetricsViewer, days: Annotated[int, Query(ge=1, le=90)] = 7) -> dict:
    """prnter health and cost summary over the last `days` (from stored turn metadata)."""
    return ai_metrics.summary(db, days)


@router.get("/chats", response_model=ChatList)
def list_chats(
    db: DB,
    _: ChatsViewer,
    days: Annotated[int, Query(ge=1, le=90)] = 7,
    q: Annotated[str | None, Query(max_length=200)] = None,
    flag: ChatFlag | None = None,
    sort: ChatSort = "recent",
) -> ChatList:
    """Conversations active in the last `days` with cost, flags and the customer's orders."""
    return admin_chats.list_chats(db, days=days, q=q, flag=flag, sort=sort)


@router.get("/chats/{conv_id}", response_model=ChatDetail)
def get_chat(conv_id: uuid.UUID, db: DB, admin: ChatsViewer) -> ChatDetail:
    """One conversation with per-answer traces; opening it is audit-logged."""
    detail = admin_chats.get_chat(db, admin, conv_id)
    if detail is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not found")
    return detail
