"""Pricing: quantity discount tiers and saved quotes.

Quotes are immutable snapshots: inputs, the full breakdown and the price list version they were
computed with. Money is integer minor units (haléře); percentages are basis points.
"""

import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models.content import OwnedMixin


class DiscountTier(Base):
    __tablename__ = "discount_tiers"

    min_quantity: Mapped[int] = mapped_column(Integer, primary_key=True)
    percent_bp: Mapped[int] = mapped_column(Integer)  # 500 = 5 %

    __table_args__ = (
        CheckConstraint("min_quantity > 0", name="tier_min_positive"),
        CheckConstraint("percent_bp >= 0 AND percent_bp < 10000", name="tier_percent_range"),
    )


class Quote(OwnedMixin, Base):
    __tablename__ = "quotes"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))
    design_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("designs.id", ondelete="SET NULL")
    )
    inputs: Mapped[dict] = mapped_column(JSONB)
    breakdown: Mapped[dict] = mapped_column(JSONB)
    total_minor: Mapped[int] = mapped_column(Integer)
    currency: Mapped[str] = mapped_column(String(3))
    price_list: Mapped[str] = mapped_column(String(32))
    source: Mapped[str] = mapped_column(String(16))  # api | assistant
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    __table_args__ = (CheckConstraint("total_minor >= 0", name="quote_total_non_negative"),)
