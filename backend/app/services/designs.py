"""Designs: catalog-aware validation, ownership, revisions and optimistic concurrency."""

import math
import uuid
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.authz import Principal, ensure_owner, is_owner, owner_fields
from app.models import Asset, Design, DesignRevision, Product
from app.schemas.designs import DesignDocument, DesignOut, Placement
from app.services import catalog

EPS = 1e-6


@dataclass(frozen=True)
class FieldError:
    field: str
    code: str


class DesignValidationError(Exception):
    def __init__(self, errors: list[FieldError]) -> None:
        super().__init__("invalid design")
        self.errors = errors


class RevisionConflictError(Exception):
    def __init__(self, current_revision: int) -> None:
        super().__init__("revision conflict")
        self.current_revision = current_revision


class UnknownProductError(Exception):
    pass


def placement_fits(p: Placement, width_mm: float, height_mm: float) -> bool:
    """True if the (rotated) placement rectangle lies fully inside the print area."""
    cx = (p.x + p.width / 2) * width_mm
    cy = (p.y + p.height / 2) * height_mm
    a = p.width * width_mm / 2
    b = p.height * height_mm / 2
    t = math.radians(p.rotation)
    ex = abs(a * math.cos(t)) + abs(b * math.sin(t))
    ey = abs(a * math.sin(t)) + abs(b * math.cos(t))
    return (
        cx - ex >= -EPS
        and cy - ey >= -EPS
        and cx + ex <= width_mm + EPS
        and cy + ey <= height_mm + EPS
    )


def validate_document(
    db: Session, principal: Principal, product: Product, doc: DesignDocument
) -> None:
    errors: list[FieldError] = []
    variants = [v for v in product.variants if v.active]
    colors = {v.color_code for v in variants}
    if doc.color_code not in colors:
        errors.append(FieldError("color_code", "unknown_color"))
    sizes = {v.size for v in variants if v.color_code == doc.color_code}
    for size in doc.quantities:
        if size not in sizes:
            errors.append(FieldError(f"quantities.{size}", "unknown_size"))

    areas = {a.code: a for a in product.print_areas}
    asset_ids = {p.asset_id for p in doc.placements}
    owned = {
        a.id
        for a in db.scalars(select(Asset).where(Asset.id.in_(asset_ids)))
        if is_owner(a, principal)
    }
    for i, p in enumerate(doc.placements):
        prefix = f"placements.{i}"
        area = areas.get(p.area)
        if area is None:
            errors.append(FieldError(f"{prefix}.area", "unknown_area"))
            continue
        if p.method not in area.methods:
            errors.append(FieldError(f"{prefix}.method", "method_not_allowed"))
        if not placement_fits(p, area.width_mm, area.height_mm):
            errors.append(FieldError(prefix, "outside_print_area"))
        if p.asset_id not in owned:
            # Same code for "missing" and "someone else's" — no existence leak.
            errors.append(FieldError(f"{prefix}.asset_id", "unknown_asset"))
    if errors:
        raise DesignValidationError(errors)


def _out(design: Design, slug: str) -> DesignOut:
    return DesignOut(
        id=design.id,
        product_slug=slug,
        revision=design.revision,
        document=DesignDocument.model_validate(design.document),
        updated_at=design.updated_at,
    )


def create_design(db: Session, principal: Principal, slug: str, doc: DesignDocument) -> DesignOut:
    product = catalog.get_product(db, slug)
    if product is None:
        raise UnknownProductError
    validate_document(db, principal, product, doc)
    data = doc.model_dump(mode="json")
    design = Design(product_id=product.id, revision=1, document=data, **owner_fields(principal))
    db.add(design)
    db.flush()
    db.add(DesignRevision(design_id=design.id, revision=1, document=data))
    db.flush()
    db.refresh(design)
    return _out(design, slug)


def get_design(db: Session, principal: Principal, design_id: uuid.UUID) -> DesignOut:
    design = ensure_owner(db.get(Design, design_id), principal)
    return _out(design, db.get(Product, design.product_id).slug)


def list_designs(db: Session, principal: Principal) -> list[DesignOut]:
    q = select(Design, Product.slug).join(Product, Design.product_id == Product.id)
    if principal.user_id:
        q = q.where(Design.owner_user_id == principal.user_id)
    else:
        q = q.where(Design.owner_session_id == principal.session_id, Design.owner_user_id.is_(None))
    return [_out(d, slug) for d, slug in db.execute(q.order_by(Design.updated_at.desc()))]


def update_design(
    db: Session,
    principal: Principal,
    design_id: uuid.UUID,
    expected_revision: int,
    doc: DesignDocument,
) -> DesignOut:
    # Row lock: concurrent PATCHes serialize, so exactly one wins per revision.
    design = db.scalar(select(Design).where(Design.id == design_id).with_for_update())
    design = ensure_owner(design, principal)
    if design.revision != expected_revision:
        raise RevisionConflictError(design.revision)
    product = db.get(Product, design.product_id)
    validate_document(db, principal, product, doc)
    data = doc.model_dump(mode="json")
    design.revision += 1
    design.document = data
    db.add(DesignRevision(design_id=design.id, revision=design.revision, document=data))
    db.flush()
    db.refresh(design)
    return _out(design, product.slug)


def delete_design(db: Session, principal: Principal, design_id: uuid.UUID) -> None:
    """The customer's own design. Orders keep their snapshot (design_id SET NULL); uploaded
    logos stay in the customer's files until retention or erasure removes them."""
    db.delete(ensure_owner(db.get(Design, design_id), principal))
    db.flush()
