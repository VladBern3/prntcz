import uuid
from dataclasses import asdict

from fastapi import APIRouter, HTTPException, status

from app.api.deps import DB, CurrentPrincipal
from app.schemas.designs import DesignCreate, DesignOut, DesignPatch
from app.services import designs

router = APIRouter(prefix="/designs", tags=["designs"])


def _invalid(e: designs.DesignValidationError) -> HTTPException:
    return HTTPException(
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        {"code": "invalid_design", "errors": [asdict(x) for x in e.errors]},
    )


@router.post("", response_model=DesignOut, status_code=status.HTTP_201_CREATED)
def create(body: DesignCreate, db: DB, principal: CurrentPrincipal) -> DesignOut:
    try:
        out = designs.create_design(db, principal, body.product_slug, body.document)
    except designs.UnknownProductError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not found") from None
    except designs.DesignValidationError as e:
        raise _invalid(e) from None
    db.commit()
    return out


@router.get("", response_model=list[DesignOut])
def list_mine(db: DB, principal: CurrentPrincipal) -> list[DesignOut]:
    return designs.list_designs(db, principal)


@router.get("/{design_id}", response_model=DesignOut)
def get(design_id: uuid.UUID, db: DB, principal: CurrentPrincipal) -> DesignOut:
    return designs.get_design(db, principal, design_id)


@router.patch("/{design_id}", response_model=DesignOut)
def update(
    design_id: uuid.UUID, body: DesignPatch, db: DB, principal: CurrentPrincipal
) -> DesignOut:
    try:
        out = designs.update_design(db, principal, design_id, body.expected_revision, body.document)
    except designs.RevisionConflictError as e:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            {"code": "revision_conflict", "current_revision": e.current_revision},
        ) from None
    except designs.DesignValidationError as e:
        raise _invalid(e) from None
    db.commit()
    return out


@router.delete("/{design_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(design_id: uuid.UUID, db: DB, principal: CurrentPrincipal) -> None:
    designs.delete_design(db, principal, design_id)
    db.commit()
