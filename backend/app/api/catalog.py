from fastapi import APIRouter, HTTPException, status

from app.api.deps import DB, CatalogManager
from app.schemas.catalog import AdminProductPatch, AdminVariantPatch, DiscountTierOut, ProductOut
from app.services import catalog

router = APIRouter(tags=["catalog"])
admin_router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/products", response_model=list[ProductOut])
def list_products(db: DB) -> list[ProductOut]:
    return catalog.list_products(db)


@router.get("/products/{slug}", response_model=ProductOut)
def get_product(slug: str, db: DB) -> ProductOut:
    p = catalog.get_product_out(db, slug)
    if p is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not found")
    return p


@router.get("/discount-tiers", response_model=list[DiscountTierOut])
def list_discount_tiers(db: DB) -> list[DiscountTierOut]:
    return catalog.discount_tiers(db)


# Admin operations live outside the public assistant: the chat agent never gets these tools.
@admin_router.patch("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def patch_product(product_id: int, body: AdminProductPatch, db: DB, admin: CatalogManager) -> None:
    if catalog.admin_patch_product(db, admin, product_id, body) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not found")
    db.commit()


@admin_router.patch("/variants/{variant_id}", status_code=status.HTTP_204_NO_CONTENT)
def patch_variant(variant_id: int, body: AdminVariantPatch, db: DB, admin: CatalogManager) -> None:
    if catalog.admin_patch_variant(db, admin, variant_id, body) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not found")
    db.commit()
