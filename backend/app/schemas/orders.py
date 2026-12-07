"""Order API schemas: the customer's checkout form and order views (customer and admin)."""

import uuid
from datetime import datetime
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

from app.models import DeliveryMethod, OrderStatus
from app.schemas.contact import normalize_phone
from app.schemas.designs import DesignDocument
from app.schemas.quotes import QuoteLine


class OrderIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    design_id: uuid.UUID
    # The revision the customer reviewed: a design changed in another tab is not ordered blindly.
    expected_revision: Annotated[int, Field(ge=1)]
    name: Annotated[str, Field(min_length=1, max_length=120)]
    email: EmailStr
    phone: Annotated[str, Field(min_length=8, max_length=24)]
    delivery_method: DeliveryMethod
    pickup_point: Annotated[str | None, Field(max_length=300)] = None
    note: Annotated[str | None, Field(max_length=1000)] = None

    @field_validator("phone")
    @classmethod
    def _phone(cls, v: str) -> str:
        return normalize_phone(v) or ""

    @model_validator(mode="after")
    def _pickup_point(self) -> Self:
        if self.delivery_method is DeliveryMethod.ZASILKOVNA and not self.pickup_point:
            raise ValueError("pickup_point is required for Zásilkovna")
        if self.delivery_method is DeliveryMethod.PICKUP:
            self.pickup_point = None
        return self


class Pricing(BaseModel):
    lines: list[QuoteLine]
    total_quantity: int
    discount_percent: float
    price_list: str
    indicative: bool
    vat_included: bool = True
    delivery_included: bool = False


class OrderOut(BaseModel):
    """What the customer sees about their own order."""

    id: uuid.UUID
    number: int
    status: OrderStatus
    created_at: datetime
    product_slug: str
    design_id: uuid.UUID | None
    document: DesignDocument
    pricing: Pricing
    total_minor: int
    currency: str
    delivery_method: DeliveryMethod
    pickup_point: str | None


class AdminOrderSummary(BaseModel):
    id: uuid.UUID
    number: int
    status: OrderStatus
    created_at: datetime
    customer_name: str
    email: str
    phone: str
    delivery_method: DeliveryMethod
    total_quantity: int
    total_minor: int
    currency: str


class ProductionPlacement(BaseModel):
    """Everything needed to make one logo: where, how, how big, and the source file quality."""

    index: int
    area: str
    area_name: str
    method: str
    asset_id: uuid.UUID
    original_filename: str
    width_px: int
    height_px: int
    width_mm: float
    height_mm: float
    x_mm: float  # offset of the logo box from the area's top-left corner
    y_mm: float
    rotation: float
    dpi: int  # source pixels per inch at the ordered size (print quality check)


class AdminOrderDetail(AdminOrderSummary):
    owner: str  # "guest" or the account email
    pickup_point: str | None
    customer_note: str | None
    admin_note: str | None
    status_changed_at: datetime
    product_slug: str
    product_name: str
    color_code: str
    color_name: str
    color_hex: str
    document: DesignDocument
    pricing: Pricing
    production: list[ProductionPlacement]
    allowed_transitions: list[OrderStatus]


class AdminOrderPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: OrderStatus | None = None
    admin_note: Annotated[str | None, Field(max_length=5000)] = None
