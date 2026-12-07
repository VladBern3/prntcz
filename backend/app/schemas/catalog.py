from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


class VariantOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sku: str
    color_code: str
    color_name_cs: str
    color_name_en: str
    color_hex: str
    size: str
    in_stock: bool


class PrintAreaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: str
    name_cs: str
    name_en: str
    width_mm: int
    height_mm: int
    methods: list[str]
    prices_minor: dict[str, int]  # per piece and method, incl. VAT (the public price list)


class DiscountTierOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    min_quantity: int
    percent_bp: int  # 500 = 5 %


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    name_cs: str
    name_en: str
    description_cs: str
    description_en: str
    base_price_minor: int
    embroidery_setup_minor: int
    currency: str
    variants: list[VariantOut]
    print_areas: list[PrintAreaOut]


class AdminProductPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    base_price_minor: Annotated[int, Field(ge=0, le=10_000_000)] | None = None
    active: bool | None = None


class AdminVariantPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    stock: Annotated[int, Field(ge=0, le=1_000_000)] | None = None
    active: bool | None = None
