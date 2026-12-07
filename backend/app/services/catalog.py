"""Catalog reads and admin mutations. Postgres is the source of truth for prices and stock."""

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.authz import Principal
from app.models import AuditEvent, DiscountTier, Product, Variant
from app.schemas.catalog import (
    AdminProductPatch,
    AdminVariantPatch,
    DiscountTierOut,
    PrintAreaOut,
    ProductOut,
    VariantOut,
)


def _to_out(p: Product) -> ProductOut:
    variants = [
        VariantOut(
            id=v.id,
            sku=v.sku,
            color_code=v.color_code,
            color_name_cs=v.color_name_cs,
            color_name_en=v.color_name_en,
            color_hex=v.color_hex,
            size=v.size,
            in_stock=v.stock > 0,  # exact stock is not public
        )
        for v in p.variants
        if v.active
    ]
    return ProductOut(
        id=p.id,
        slug=p.slug,
        name_cs=p.name_cs,
        name_en=p.name_en,
        description_cs=p.description_cs,
        description_en=p.description_en,
        base_price_minor=p.base_price_minor,
        embroidery_setup_minor=p.embroidery_setup_minor,
        currency=p.currency,
        variants=variants,
        print_areas=[PrintAreaOut.model_validate(a) for a in p.print_areas],
    )


def _query():
    return select(Product).options(
        selectinload(Product.variants), selectinload(Product.print_areas)
    )


def list_products(db: Session) -> list[ProductOut]:
    rows = db.scalars(_query().where(Product.active.is_(True)).order_by(Product.id))
    return [_to_out(p) for p in rows]


def discount_tiers(db: Session) -> list[DiscountTierOut]:
    rows = db.scalars(select(DiscountTier).order_by(DiscountTier.min_quantity))
    return [DiscountTierOut.model_validate(t) for t in rows]


def get_product(db: Session, slug: str) -> Product | None:
    return db.scalar(_query().where(Product.slug == slug, Product.active.is_(True)))


def get_product_out(db: Session, slug: str) -> ProductOut | None:
    p = get_product(db, slug)
    return _to_out(p) if p else None


def _audit(db: Session, actor: Principal, action: str, target: str, changes: dict) -> None:
    db.add(AuditEvent(actor_user_id=actor.user_id, action=action, target=target, data=changes))


def admin_patch_product(
    db: Session, actor: Principal, product_id: int, patch: AdminProductPatch
) -> Product | None:
    p = db.get(Product, product_id)
    if p is None:
        return None
    changes = {
        k: {"from": getattr(p, k), "to": v} for k, v in patch.model_dump(exclude_none=True).items()
    }
    for k, change in changes.items():
        setattr(p, k, change["to"])
    _audit(db, actor, "product.update", f"product:{p.id}", changes)
    return p


def admin_patch_variant(
    db: Session, actor: Principal, variant_id: int, patch: AdminVariantPatch
) -> Variant | None:
    v = db.get(Variant, variant_id)
    if v is None:
        return None
    changes = {
        k: {"from": getattr(v, k), "to": val}
        for k, val in patch.model_dump(exclude_none=True).items()
    }
    for k, change in changes.items():
        setattr(v, k, change["to"])
    _audit(db, actor, "variant.update", f"variant:{v.id}", changes)
    return v
