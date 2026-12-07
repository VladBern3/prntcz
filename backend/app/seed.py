"""Synthetic catalog seed (idempotent). Real prices/stock must come from the owner."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import PrintArea, Product, Variant

COLORS = [
    ("white", "Bílá", "White", "#ffffff"),
    ("black", "Černá", "Black", "#111111"),
    ("navy", "Námořnická modrá", "Navy", "#1f2a44"),
    ("red", "Červená", "Red", "#c62828"),
]
SIZES = ["S", "M", "L", "XL", "XXL"]
AREAS = [
    ("front", "Přední strana", "Front", 300, 400, ["print", "embroidery"]),
    ("back", "Zadní strana", "Back", 300, 400, ["print", "embroidery"]),
    ("left_chest", "Levá hruď", "Left chest", 100, 100, ["print", "embroidery"]),
]


def seed_catalog(db: Session) -> bool:
    """Create the t-shirt if missing. Returns True if anything was created."""
    if db.scalar(select(Product.id).where(Product.slug == "classic-tshirt")):
        return False
    product = Product(
        slug="classic-tshirt",
        name_cs="Klasické tričko",
        name_en="Classic t-shirt",
        description_cs="100% bavlna, 180 g/m². Vhodné pro potisk i výšivku.",
        description_en="100% cotton, 180 g/m². Suitable for print and embroidery.",
        base_price_minor=29900,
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
        PrintArea(code=c, name_cs=cs, name_en=en, width_mm=w, height_mm=h, methods=m)
        for c, cs, en, w, h, m in AREAS
    ]
    db.add(product)
    db.flush()
    return True
