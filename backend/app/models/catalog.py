"""Catalog: products, variants (color x size) and print areas.

Money is stored as integer minor units (CZK haléře), never floats.
"""

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(80), unique=True)
    name_cs: Mapped[str] = mapped_column(String(200))
    name_en: Mapped[str] = mapped_column(String(200))
    description_cs: Mapped[str] = mapped_column(String(2000), default="")
    description_en: Mapped[str] = mapped_column(String(2000), default="")
    base_price_minor: Mapped[int] = mapped_column(Integer)
    currency: Mapped[str] = mapped_column(String(3), default="CZK")
    # One-time preparation fee per embroidered area (a new stitch file each).
    embroidery_setup_minor: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    active: Mapped[bool] = mapped_column(Boolean, default=True)

    variants: Mapped[list["Variant"]] = relationship(
        back_populates="product", order_by="Variant.id", cascade="all, delete-orphan"
    )
    print_areas: Mapped[list["PrintArea"]] = relationship(
        back_populates="product", order_by="PrintArea.id", cascade="all, delete-orphan"
    )

    __table_args__ = (CheckConstraint("base_price_minor >= 0", name="price_non_negative"),)


class Variant(Base):
    __tablename__ = "variants"

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"))
    sku: Mapped[str] = mapped_column(String(64), unique=True)
    color_code: Mapped[str] = mapped_column(String(32))
    color_name_cs: Mapped[str] = mapped_column(String(64))
    color_name_en: Mapped[str] = mapped_column(String(64))
    color_hex: Mapped[str] = mapped_column(String(7))
    size: Mapped[str] = mapped_column(String(8))
    stock: Mapped[int] = mapped_column(Integer, default=0)
    active: Mapped[bool] = mapped_column(Boolean, default=True)

    product: Mapped[Product] = relationship(back_populates="variants")

    __table_args__ = (
        UniqueConstraint("product_id", "color_code", "size", name="uq_variant_color_size"),
        CheckConstraint("stock >= 0", name="stock_non_negative"),
    )


class PrintArea(Base):
    __tablename__ = "print_areas"

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"))
    code: Mapped[str] = mapped_column(String(32))  # front | back | left_chest
    name_cs: Mapped[str] = mapped_column(String(64))
    name_en: Mapped[str] = mapped_column(String(64))
    width_mm: Mapped[int] = mapped_column(Integer)
    height_mm: Mapped[int] = mapped_column(Integer)
    methods: Mapped[list[str]] = mapped_column(ARRAY(String(32)))  # print | embroidery
    # Per-item decoration price by method, e.g. {"print": 6000, "embroidery": 9000}.
    prices_minor: Mapped[dict[str, int]] = mapped_column(JSONB, default=dict, server_default="{}")

    product: Mapped[Product] = relationship(back_populates="print_areas")

    __table_args__ = (UniqueConstraint("product_id", "code", name="uq_print_area_code"),)
