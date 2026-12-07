"""Quote and stock schemas. Shared by the API, the assistant's tools and (M7) MCP.

Requests carry only what the customer chooses; every price comes from the server.
"""

import uuid
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Size = Annotated[str, Field(min_length=1, max_length=8)]
Quantity = Annotated[int, Field(ge=1, le=10_000)]


class Decoration(BaseModel):
    model_config = ConfigDict(extra="forbid")

    area: Annotated[str, Field(max_length=32, description="Print area code, e.g. left_chest")]
    method: Literal["print", "embroidery"]


class QuoteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    product_slug: Annotated[str, Field(max_length=80)] = "classic-tshirt"
    color_code: Annotated[str, Field(max_length=32)]
    quantities: Annotated[dict[Size, Quantity], Field(min_length=1, max_length=10)]
    decorations: Annotated[list[Decoration], Field(max_length=5)] = []
    design_id: uuid.UUID | None = None  # optional link to the customer's own design


class StockRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    product_slug: Annotated[str, Field(max_length=80)] = "classic-tshirt"
    color_code: Annotated[str, Field(max_length=32)]
    quantities: Annotated[dict[Size, Quantity], Field(min_length=1, max_length=10)]


class StockLine(BaseModel):
    size: str
    requested: int
    available: bool


class QuoteLine(BaseModel):
    code: Literal["garment", "decoration", "discount", "setup"]
    label: str
    quantity: int
    unit_minor: int
    total_minor: int


class QuoteOut(BaseModel):
    id: uuid.UUID
    product_slug: str
    color_code: str
    quantities: dict[str, int]
    decorations: list[Decoration]
    lines: list[QuoteLine]
    total_quantity: int
    discount_percent: float
    total_minor: int
    currency: str
    vat_included: bool = True
    delivery_included: bool = False
    price_list: str
    indicative: bool  # demo price list: an estimate, not an offer
    stock: list[StockLine]
    created_at: datetime
    expires_at: datetime
    expired: bool = False
