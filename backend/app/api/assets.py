import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, UploadFile, status
from pydantic import BaseModel

from app.api.deps import DB, CurrentPrincipal
from app.core.authz import ensure_owner
from app.core.config import get_settings
from app.models import Asset
from app.services import assets
from app.services.storage import Storage, get_storage

router = APIRouter(prefix="/assets", tags=["assets"])
StorageDep = Annotated[Storage, Depends(get_storage)]

MULTIPART_OVERHEAD = 64 * 1024


class AssetOut(BaseModel):
    id: uuid.UUID
    original_filename: str
    width_px: int
    height_px: int


@router.post("", response_model=AssetOut, status_code=status.HTTP_201_CREATED)
def upload(
    file: UploadFile, request: Request, db: DB, storage: StorageDep, principal: CurrentPrincipal
) -> AssetOut:
    limit = get_settings().max_upload_bytes
    # Early reject by declared size; the reverse proxy must also cap request bodies in production.
    declared = request.headers.get("content-length")
    if declared and declared.isdigit() and int(declared) > limit + MULTIPART_OVERHEAD:
        raise HTTPException(status.HTTP_413_CONTENT_TOO_LARGE, "file_too_large")
    data = file.file.read(limit + 1)
    try:
        asset = assets.create_asset(db, storage, principal, data, file.filename)
    except assets.AssetRejectedError as e:
        code = (
            status.HTTP_413_CONTENT_TOO_LARGE
            if e.reason == "file_too_large"
            else status.HTTP_422_UNPROCESSABLE_CONTENT
        )
        raise HTTPException(code, e.reason) from None
    db.commit()
    return AssetOut.model_validate(asset, from_attributes=True)


@router.get("/{asset_id}/content")
def content(
    asset_id: uuid.UUID, db: DB, storage: StorageDep, principal: CurrentPrincipal
) -> Response:
    asset = ensure_owner(db.get(Asset, asset_id), principal)
    return Response(
        storage.get(asset.storage_key),
        media_type="image/png",
        headers={
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "private, max-age=3600",
            "Content-Disposition": "inline",
        },
    )
