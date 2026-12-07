"""Synthetic catalog seed (idempotent). Real prices/stock must come from the owner."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import DiscountTier, PrintArea, Product, Variant

COLORS = [
    ("white", "Bílá", "White", "#ffffff"),
    ("black", "Černá", "Black", "#111111"),
    ("navy", "Námořnická modrá", "Navy", "#1f2a44"),
    ("red", "Červená", "Red", "#c62828"),
]
SIZES = ["S", "M", "L", "XL", "XXL"]
# DEMO price list (owner-approved for development, 2026-12-07), CZK haléře incl. VAT.
LARGE = {"print": 12000, "embroidery": 18000}
SMALL = {"print": 6000, "embroidery": 9000}
AREAS = [
    ("front", "Přední strana", "Front", 300, 400, ["print", "embroidery"], LARGE),
    ("back", "Zadní strana", "Back", 300, 400, ["print", "embroidery"], LARGE),
    ("left_chest", "Levá hruď", "Left chest", 100, 100, ["print", "embroidery"], SMALL),
]
EMBROIDERY_SETUP = 49000
DISCOUNT_TIERS = [(10, 500), (25, 1000), (50, 1500), (100, 2000)]  # (min quantity, basis points)


def seed_discount_tiers(db: Session) -> None:
    if db.scalar(select(DiscountTier.min_quantity).limit(1)) is None:
        db.add_all(DiscountTier(min_quantity=q, percent_bp=bp) for q, bp in DISCOUNT_TIERS)
        db.flush()


def seed_catalog(db: Session) -> bool:
    """Create the t-shirt and the demo discount tiers if missing. True if the t-shirt was new."""
    seed_discount_tiers(db)
    if db.scalar(select(Product.id).where(Product.slug == "classic-tshirt")):
        return False
    product = Product(
        slug="classic-tshirt",
        name_cs="Klasické tričko",
        name_en="Classic t-shirt",
        description_cs="100% bavlna, 180 g/m². Vhodné pro potisk i výšivku.",
        description_en="100% cotton, 180 g/m². Suitable for print and embroidery.",
        base_price_minor=29900,
        embroidery_setup_minor=EMBROIDERY_SETUP,
        currency="CZK",
    )
    product.variants = [
        Variant(
            sku=f"TSH-{code.upper()}-{size}",
            color_code=code,
            color_name_cs=cs,
            color_name_en=en,
            color_hex=hex_,
            size=size,
            stock=50,
        )
        for code, cs, en, hex_ in COLORS
        for size in SIZES
    ]
    product.print_areas = [
        PrintArea(
            code=c, name_cs=cs, name_en=en, width_mm=w, height_mm=h, methods=m, prices_minor=p
        )
        for c, cs, en, w, h, m, p in AREAS
    ]
    db.add(product)
    db.flush()
    return True
