"""Orders: a customer's request to produce a design (no online payment; ADR 0010).

An order is a frozen snapshot: the design document, the product color, the price breakdown and
the logo files at the time of ordering. Later edits to the design do not change what goes into
production. Orders are business records: retention purges and "delete my data" keep them (the
contract and accounting are the legal basis) together with the logo files they reference.
"""

import enum
import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Sequence,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base

ORDER_NUMBER = Sequence("order_number_seq", start=1001)


class OrderStatus(enum.StrEnum):
    NEW = "new"
    CONFIRMED = "confirmed"
    IN_PRODUCTION = "in_production"
    DISPATCHED = "dispatched"  # sent to the pickup point, or ready for personal pickup
    COMPLETED = "completed"
    CANCELLED = "cancelled"


# Allowed status changes (admin). Cancelling is possible until the order leaves the shop.
TRANSITIONS: dict[OrderStatus, frozenset[OrderStatus]] = {
    OrderStatus.NEW: frozenset({OrderStatus.CONFIRMED, OrderStatus.CANCELLED}),
    OrderStatus.CONFIRMED: frozenset({OrderStatus.IN_PRODUCTION, OrderStatus.CANCELLED}),
    OrderStatus.IN_PRODUCTION: frozenset({OrderStatus.DISPATCHED, OrderStatus.CANCELLED}),
    OrderStatus.DISPATCHED: frozenset({OrderStatus.COMPLETED}),
    OrderStatus.COMPLETED: frozenset(),
    OrderStatus.CANCELLED: frozenset(),
}


class DeliveryMethod(enum.StrEnum):
    PICKUP = "pickup"  # osobní odběr
    ZASILKOVNA = "zasilkovna"  # Zásilkovna pickup point (free text for now, no API)


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    number: Mapped[int] = mapped_column(
        Integer, ORDER_NUMBER, server_default=ORDER_NUMBER.next_value(), unique=True
    )
    # Not OwnedMixin: an erased account must not cascade-delete its orders.
    owner_session_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("auth_sessions.id", ondelete="SET NULL"), index=True
    )
    owner_user_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    status: Mapped[str] = mapped_column(String(20), default=OrderStatus.NEW, index=True)

    customer_name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(320))
    phone: Mapped[str] = mapped_column(String(20))
    delivery_method: Mapped[str] = mapped_column(String(16))
    pickup_point: Mapped[str | None] = mapped_column(String(300))
    customer_note: Mapped[str | None] = mapped_column(Text)
    admin_note: Mapped[str | None] = mapped_column(Text)

    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    design_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("designs.id", ondelete="SET NULL")
    )
    design_revision: Mapped[int] = mapped_column(Integer)
    document: Mapped[dict] = mapped_column(JSONB)  # frozen design document
    quote_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("quotes.id", ondelete="SET NULL"))
    pricing: Mapped[dict] = mapped_column(JSONB)  # frozen quote breakdown
    total_minor: Mapped[int] = mapped_column(Integer)
    currency: Mapped[str] = mapped_column(String(3))

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    status_changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('new','confirmed','in_production','dispatched','completed','cancelled')",
            name="order_status_valid",
        ),
        CheckConstraint("delivery_method IN ('pickup','zasilkovna')", name="order_delivery_valid"),
        CheckConstraint(
            "delivery_method <> 'zasilkovna' OR pickup_point IS NOT NULL",
            name="order_pickup_point_required",
        ),
        CheckConstraint("total_minor >= 0", name="order_total_non_negative"),
    )


class OrderAsset(Base):
    """Logo files an order needs for production. RESTRICT: they outlive purges and erasure."""

    __tablename__ = "order_assets"

    order_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"), primary_key=True
    )
    asset_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("assets.id", ondelete="RESTRICT"), primary_key=True, index=True
    )
