"""Orders: checkout from a saved design, the customer's own orders, and the admin workflow.

Prices come from the pricing service (same as quotes and prnter); nothing here computes money.
Ownership follows designs: the session, then the account after sign-in. Admin functions are only
reachable through the admin routes (orders.view / orders.manage); status changes are audited.
"""

import uuid
from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.authz import Principal, ensure_owner, is_owner, not_found
from app.models import (
    Asset,
    AuditEvent,
    Design,
    Order,
    OrderAsset,
    OrderStatus,
    Product,
    User,
)
from app.models.orders import TRANSITIONS
from app.schemas.designs import DesignDocument
from app.schemas.orders import (
    AdminOrderDetail,
    AdminOrderPatch,
    AdminOrderSummary,
    OrderIn,
    OrderOut,
    Pricing,
    ProductionPlacement,
)
from app.schemas.quotes import QuoteRequest
from app.services import pricing
from app.services.designs import DesignValidationError, FieldError, RevisionConflictError


class OrderError(DesignValidationError):
    """The design cannot be ordered as it is (empty, out of stock...)."""


class TransitionError(Exception):
    def __init__(self, current: str, wanted: str) -> None:
        super().__init__(f"{current} -> {wanted}")
        self.current, self.wanted = current, wanted


def create_order(db: Session, principal: Principal, body: OrderIn) -> Order:
    design = ensure_owner(db.get(Design, body.design_id), principal)  # 404 for someone else's
    if design.revision != body.expected_revision:
        raise RevisionConflictError(design.revision)
    product = db.get(Product, design.product_id)
    doc = DesignDocument.model_validate(design.document)
    errors = []
    if not doc.placements:
        errors.append(FieldError("document.placements", "no_logo"))
    if sum(doc.quantities.values()) < 1:
        errors.append(FieldError("document.quantities", "no_items"))
    if errors:
        raise OrderError(errors)

    req = QuoteRequest(
        **pricing.request_from_design(product.slug, design.document), design_id=design.id
    )
    quote = pricing.create_quote(db, principal, req, source="order")  # validates again
    missing = [s.size for s in quote.stock if not s.available]
    if missing:
        raise OrderError([FieldError(f"quantities.{size}", "out_of_stock") for size in missing])

    order = Order(
        owner_session_id=principal.session_id,
        owner_user_id=principal.user_id,
        status=OrderStatus.NEW,
        customer_name=body.name,
        email=body.email.lower(),
        phone=body.phone,
        delivery_method=body.delivery_method,
        pickup_point=body.pickup_point,
        customer_note=body.note or None,
        product_id=product.id,
        design_id=design.id,
        design_revision=design.revision,
        document=design.document,
        quote_id=quote.id,
        pricing=Pricing(
            lines=quote.lines,
            total_quantity=quote.total_quantity,
            discount_percent=quote.discount_percent,
            price_list=quote.price_list,
            indicative=quote.indicative,
        ).model_dump(mode="json"),
        total_minor=quote.total_minor,
        currency=quote.currency,
    )
    db.add(order)
    db.flush()
    for asset_id in sorted({p.asset_id for p in doc.placements}):
        db.add(OrderAsset(order_id=order.id, asset_id=asset_id))
    db.add(
        AuditEvent(
            actor_user_id=principal.user_id,
            action="order.created",
            target=f"order:{order.number}",
            data={"total_minor": order.total_minor, "delivery": order.delivery_method},
        )
    )
    db.flush()
    db.refresh(order)  # number comes from the sequence
    return order


def _out(order: Order, slug: str) -> OrderOut:
    return OrderOut(
        id=order.id,
        number=order.number,
        status=order.status,
        created_at=order.created_at,
        product_slug=slug,
        design_id=order.design_id,
        document=DesignDocument.model_validate(order.document),
        pricing=Pricing.model_validate(order.pricing),
        total_minor=order.total_minor,
        currency=order.currency,
        delivery_method=order.delivery_method,
        pickup_point=order.pickup_point,
    )


def _owned(principal: Principal):
    if principal.user_id is not None:
        return Order.owner_user_id == principal.user_id
    return (Order.owner_session_id == principal.session_id) & Order.owner_user_id.is_(None)


def list_mine(db: Session, principal: Principal) -> list[OrderOut]:
    rows = db.execute(
        select(Order, Product.slug)
        .join(Product, Product.id == Order.product_id)
        .where(_owned(principal))
        .order_by(Order.created_at.desc())
    ).all()
    return [_out(o, slug) for o, slug in rows]


def get_mine(db: Session, principal: Principal, order_id: uuid.UUID) -> OrderOut:
    order = db.get(Order, order_id)
    if order is None or not is_owner(order, principal):
        raise not_found()
    return _out(order, db.get(Product, order.product_id).slug)


# --- admin ---


def _summary(o: Order) -> dict:
    return {
        "id": o.id,
        "number": o.number,
        "status": o.status,
        "created_at": o.created_at,
        "customer_name": o.customer_name,
        "email": o.email,
        "phone": o.phone,
        "delivery_method": o.delivery_method,
        "total_quantity": o.pricing.get("total_quantity", 0),
        "total_minor": o.total_minor,
        "currency": o.currency,
    }


def admin_list(
    db: Session, status: OrderStatus | None = None, q: str | None = None, limit: int = 100
) -> list[AdminOrderSummary]:
    stmt = select(Order).order_by(Order.number.desc()).limit(limit)
    if status is not None:
        stmt = stmt.where(Order.status == status)
    if q:
        like = f"%{q.strip().lower()}%"
        cond = func.lower(Order.customer_name).like(like) | Order.email.like(like)
        if q.strip().lstrip("#").isdigit():
            cond = cond | (Order.number == int(q.strip().lstrip("#")))
        stmt = stmt.where(cond)
    return [AdminOrderSummary(**_summary(o)) for o in db.scalars(stmt)]


def _production(db: Session, product: Product, doc: DesignDocument) -> list[ProductionPlacement]:
    areas = {a.code: a for a in product.print_areas}
    assets = {
        a.id: a
        for a in db.scalars(select(Asset).where(Asset.id.in_({p.asset_id for p in doc.placements})))
    }
    out = []
    for i, p in enumerate(doc.placements):
        area, asset = areas.get(p.area), assets.get(p.asset_id)
        if area is None or asset is None:  # catalog changed since ordering: show what we can
            continue
        w_mm, h_mm = p.width * area.width_mm, p.height * area.height_mm
        out.append(
            ProductionPlacement(
                index=i,
                area=p.area,
                area_name=area.name_cs,
                method=p.method,
                asset_id=asset.id,
                original_filename=asset.original_filename,
                width_px=asset.width_px,
                height_px=asset.height_px,
                width_mm=round(w_mm, 1),
                height_mm=round(h_mm, 1),
                x_mm=round(p.x * area.width_mm, 1),
                y_mm=round(p.y * area.height_mm, 1),
                rotation=p.rotation,
                dpi=round(asset.width_px / (w_mm / 25.4)) if w_mm else 0,
            )
        )
    return out


def admin_get(db: Session, order_id: uuid.UUID) -> AdminOrderDetail:
    o = db.get(Order, order_id)
    if o is None:
        raise not_found()
    product = db.get(Product, o.product_id)
    doc = DesignDocument.model_validate(o.document)
    variant = next((v for v in product.variants if v.color_code == doc.color_code), None)
    owner = "guest"
    if o.owner_user_id is not None:
        user = db.get(User, o.owner_user_id)
        owner = user.email if user else "guest"
    return AdminOrderDetail(
        **_summary(o),
        owner=owner,
        pickup_point=o.pickup_point,
        customer_note=o.customer_note,
        admin_note=o.admin_note,
        status_changed_at=o.status_changed_at,
        product_slug=product.slug,
        product_name=product.name_cs,
        color_code=doc.color_code,
        color_name=variant.color_name_cs if variant else doc.color_code,
        color_hex=variant.color_hex if variant else "#ffffff",
        document=doc,
        pricing=Pricing.model_validate(o.pricing),
        production=_production(db, product, doc),
        allowed_transitions=sorted(TRANSITIONS[OrderStatus(o.status)]),
    )


def admin_update(
    db: Session, admin: Principal, order_id: uuid.UUID, patch: AdminOrderPatch
) -> AdminOrderDetail:
    o = db.get(Order, order_id, with_for_update=True)
    if o is None:
        raise not_found()
    data: dict = {}
    if patch.status is not None and patch.status != o.status:
        if patch.status not in TRANSITIONS[OrderStatus(o.status)]:
            raise TransitionError(o.status, patch.status)
        data["status"] = {"from": o.status, "to": patch.status.value}
        o.status = patch.status
        o.status_changed_at = datetime.now(UTC)
    if patch.admin_note is not None and patch.admin_note != (o.admin_note or ""):
        o.admin_note = patch.admin_note or None
        data["admin_note"] = "changed"  # the note itself may hold customer details
    if data:
        db.add(
            AuditEvent(
                actor_user_id=admin.user_id,
                action="order.updated",
                target=f"order:{o.number}",
                data=data,
            )
        )
    db.flush()
    return admin_get(db, order_id)


def admin_asset(db: Session, order_id: uuid.UUID, asset_id: uuid.UUID) -> Asset:
    """Admins read logo files only through an order that uses them (least privilege)."""
    link = db.get(OrderAsset, (order_id, asset_id))
    asset = db.get(Asset, asset_id) if link else None
    if asset is None:
        raise not_found()
    return asset
