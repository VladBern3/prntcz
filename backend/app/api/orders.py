"""Orders: checkout and own orders (customers), the order desk (admin)."""

import uuid
from dataclasses import asdict
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Response, status

from app.api.assets import StorageDep
from app.api.deps import DB, CurrentPrincipal, OrdersManager, OrdersViewer
from app.models import OrderStatus
from app.schemas.orders import (
    AdminOrderDetail,
    AdminOrderPatch,
    AdminOrderSummary,
    OrderIn,
    OrderOut,
)
from app.services import designs, orders

router = APIRouter(prefix="/orders", tags=["orders"])
admin_router = APIRouter(prefix="/admin/orders", tags=["admin"])


@router.post("", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def place_order(body: OrderIn, db: DB, principal: CurrentPrincipal) -> OrderOut:
    try:
        order = orders.create_order(db, principal, body)
    except designs.RevisionConflictError as e:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            {"code": "revision_conflict", "current_revision": e.current_revision},
        ) from None
    except designs.DesignValidationError as e:  # includes OrderError and PricingError
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            {"code": "invalid_order", "errors": [asdict(x) for x in e.errors]},
        ) from None
    db.commit()
    return orders.get_mine(db, principal, order.id)


@router.get("", response_model=list[OrderOut])
def my_orders(db: DB, principal: CurrentPrincipal) -> list[OrderOut]:
    return orders.list_mine(db, principal)


@router.get("/{order_id}", response_model=OrderOut)
def my_order(order_id: uuid.UUID, db: DB, principal: CurrentPrincipal) -> OrderOut:
    return orders.get_mine(db, principal, order_id)


@admin_router.get("", response_model=list[AdminOrderSummary])
def list_orders(
    db: DB,
    _: OrdersViewer,
    status_: Annotated[OrderStatus | None, Query(alias="status")] = None,
    q: Annotated[str | None, Query(max_length=120)] = None,
) -> list[AdminOrderSummary]:
    return orders.admin_list(db, status_, q)


@admin_router.get("/{order_id}", response_model=AdminOrderDetail)
def get_order(order_id: uuid.UUID, db: DB, _: OrdersViewer) -> AdminOrderDetail:
    return orders.admin_get(db, order_id)


@admin_router.patch("/{order_id}", response_model=AdminOrderDetail)
def update_order(
    order_id: uuid.UUID, body: AdminOrderPatch, db: DB, admin: OrdersManager
) -> AdminOrderDetail:
    try:
        out = orders.admin_update(db, admin, order_id, body)
    except orders.TransitionError as e:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            {"code": "invalid_transition", "from": e.current, "to": e.wanted},
        ) from None
    db.commit()
    return out


@admin_router.get("/{order_id}/assets/{asset_id}")
def order_asset(
    order_id: uuid.UUID,
    asset_id: uuid.UUID,
    db: DB,
    storage: StorageDep,
    _: OrdersViewer,
    download: bool = False,
) -> Response:
    """The original (sanitized) logo for production; only assets the order uses."""
    asset = orders.admin_asset(db, order_id, asset_id)
    name = f"{asset.id}.png"
    return Response(
        storage.get(asset.storage_key),
        media_type="image/png",
        headers={
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "private, max-age=3600",
            "Content-Disposition": f'attachment; filename="{name}"' if download else "inline",
        },
    )
