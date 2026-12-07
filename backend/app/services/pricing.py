"""Deterministic pricing and stock checks: the only source of prices for customers and prnter.

total = (base + decorations per item) x quantity - quantity discount + embroidery setup
- decorations: price per item for each (area, method) from the print area's price table;
- discount: the highest tier whose minimum is <= total quantity, applied to items only;
- setup: one-time fee per embroidered area (each needs its own stitch file).
Integer minor units throughout; discounts round half up to whole haléře.
"""

import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.authz import Principal, ensure_owner, owner_fields
from app.core.config import get_settings
from app.models import Design, DiscountTier, Product, Quote
from app.schemas.quotes import (
    Decoration,
    QuoteLine,
    QuoteOut,
    QuoteRequest,
    StockLine,
    StockRequest,
)
from app.services import catalog
from app.services.designs import DesignValidationError, FieldError


class PricingError(DesignValidationError):
    """Invalid quote or stock request (unknown color, size, area, method...)."""


def _product(db: Session, slug: str) -> Product:
    product = catalog.get_product(db, slug)
    if product is None or not product.active:
        raise PricingError([FieldError("product_slug", "unknown_product")])
    return product


def _check_variants(product: Product, color: str, quantities: dict[str, int]) -> list[StockLine]:
    variants = {v.size: v for v in product.variants if v.active and v.color_code == color}
    if not variants:
        raise PricingError([FieldError("color_code", "unknown_color")])
    errors = [
        FieldError(f"quantities.{x}", "unknown_size") for x in quantities if x not in variants
    ]
    if errors:
        raise PricingError(errors)
    return [
        StockLine(size=s, requested=n, available=variants[s].stock >= n)
        for s, n in quantities.items()
    ]


def check_stock(db: Session, req: StockRequest) -> list[StockLine]:
    return _check_variants(_product(db, req.product_slug), req.color_code, req.quantities)


def _discount_bp(db: Session, quantity: int) -> int:
    bp = db.scalar(
        select(DiscountTier.percent_bp)
        .where(DiscountTier.min_quantity <= quantity)
        .order_by(DiscountTier.min_quantity.desc())
        .limit(1)
    )
    return bp or 0


def _lines(db: Session, product: Product, req: QuoteRequest) -> list[QuoteLine]:
    qty = sum(req.quantities.values())
    lines = [
        QuoteLine(
            code="garment",
            label=f"{product.name_en} ({req.color_code})",
            quantity=qty,
            unit_minor=product.base_price_minor,
            total_minor=product.base_price_minor * qty,
        )
    ]
    areas = {a.code: a for a in product.print_areas}
    errors: list[FieldError] = []
    seen: set[str] = set()
    embroidered: list[str] = []
    for i, d in enumerate(req.decorations):
        area = areas.get(d.area)
        if area is None:
            errors.append(FieldError(f"decorations.{i}.area", "unknown_area"))
            continue
        if d.area in seen:
            errors.append(FieldError(f"decorations.{i}.area", "duplicate_area"))
            continue
        seen.add(d.area)
        price = area.prices_minor.get(d.method)
        if d.method not in area.methods or price is None:
            errors.append(FieldError(f"decorations.{i}.method", "method_not_allowed"))
            continue
        if d.method == "embroidery":
            embroidered.append(area.name_en)
        lines.append(
            QuoteLine(
                code="decoration",
                label=f"{d.method.capitalize()}, {area.name_en}",
                quantity=qty,
                unit_minor=price,
                total_minor=price * qty,
            )
        )
    if errors:
        raise PricingError(errors)

    items = sum(line.total_minor for line in lines)
    bp = _discount_bp(db, qty)
    if bp:
        discount = (items * bp + 5_000) // 10_000
        lines.append(
            QuoteLine(
                code="discount",
                label=f"Quantity discount {bp / 100:g} % ({qty} items)",
                quantity=1,
                unit_minor=-discount,
                total_minor=-discount,
            )
        )
    for name in embroidered:
        fee = product.embroidery_setup_minor
        if fee:
            lines.append(
                QuoteLine(
                    code="setup",
                    label=f"Embroidery setup (one-time), {name}",
                    quantity=1,
                    unit_minor=fee,
                    total_minor=fee,
                )
            )
    return lines


def _out(q: Quote, slug: str, now: datetime | None = None) -> QuoteOut:
    b = q.breakdown
    now = now or datetime.now(UTC)
    return QuoteOut(
        id=q.id,
        product_slug=slug,
        color_code=q.inputs["color_code"],
        quantities=q.inputs["quantities"],
        decorations=[Decoration.model_validate(d) for d in q.inputs["decorations"]],
        lines=[QuoteLine.model_validate(line) for line in b["lines"]],
        total_quantity=b["total_quantity"],
        discount_percent=b["discount_bp"] / 100,
        total_minor=q.total_minor,
        currency=q.currency,
        price_list=q.price_list,
        indicative=q.price_list.startswith("demo"),
        stock=[StockLine.model_validate(s) for s in b["stock"]],
        created_at=q.created_at,
        expires_at=q.expires_at,
        expired=q.expires_at <= now,
    )


def create_quote(db: Session, principal: Principal, req: QuoteRequest, source: str) -> QuoteOut:
    """Price the request, store an immutable snapshot owned by the caller and return it."""
    s = get_settings()
    product = _product(db, req.product_slug)
    if req.design_id is not None:
        ensure_owner(db.get(Design, req.design_id), principal)  # 404 for someone else's
    stock = _check_variants(product, req.color_code, req.quantities)
    lines = _lines(db, product, req)
    qty = sum(req.quantities.values())
    now = datetime.now(UTC)
    quote = Quote(
        product_id=product.id,
        design_id=req.design_id,
        inputs=req.model_dump(mode="json", exclude={"design_id", "product_slug"}),
        breakdown={
            "lines": [line.model_dump() for line in lines],
            "total_quantity": qty,
            "discount_bp": _discount_bp(db, qty),
            "stock": [x.model_dump() for x in stock],
        },
        total_minor=sum(line.total_minor for line in lines),
        currency=product.currency,
        price_list=s.price_list,
        source=source,
        created_at=now,
        expires_at=now + timedelta(days=s.quote_ttl_days),
        **owner_fields(principal),
    )
    db.add(quote)
    db.flush()
    return _out(quote, product.slug, now)


def get_quote(db: Session, principal: Principal, quote_id: uuid.UUID) -> QuoteOut:
    quote = ensure_owner(db.get(Quote, quote_id), principal)
    return _out(quote, db.get(Product, quote.product_id).slug)


def request_from_design(slug: str, document: dict) -> dict:
    """Quote inputs implied by a saved design: its color, quantities and decorated areas."""
    decorations: dict[str, str] = {}
    for p in document.get("placements", []):
        # Several logos in one area share one decoration; embroidery wins if methods differ.
        if decorations.get(p["area"]) != "embroidery":
            decorations[p["area"]] = p.get("method", "print")
    return {
        "product_slug": slug,
        "color_code": document["color_code"],
        "quantities": {k: v for k, v in document.get("quantities", {}).items() if v > 0},
        "decorations": [{"area": a, "method": m} for a, m in decorations.items()],
    }
