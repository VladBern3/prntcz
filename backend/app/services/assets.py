"""Artwork upload validation and sanitizing.

- The real format is sniffed by Pillow; the client's filename/MIME type is ignored.
- Only raster PNG/JPEG/WebP. SVG is rejected (it can carry scripts).
- Decompression bombs and oversized images are rejected before full decoding.
- The image is re-encoded to PNG, dropping metadata (EXIF/GPS) and any appended payload.
"""

import hashlib
import io
import unicodedata
import uuid
from dataclasses import dataclass

from PIL import Image, UnidentifiedImageError
from sqlalchemy.orm import Session

from app.core.authz import Principal, owner_fields
from app.core.config import get_settings
from app.models import Asset
from app.services.storage import Storage

ALLOWED_FORMATS = ("PNG", "JPEG", "WEBP")

# Set once at import (process-wide, not per request): Pillow raises DecompressionBombError
# above 2x this value even before our explicit side-length check.
_side = get_settings().max_image_side_px
Image.MAX_IMAGE_PIXELS = _side * _side


class AssetRejectedError(Exception):
    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


@dataclass(frozen=True)
class SanitizedImage:
    png: bytes
    width: int
    height: int


def sanitize_image(data: bytes) -> SanitizedImage:
    s = get_settings()
    if len(data) > s.max_upload_bytes:
        raise AssetRejectedError("file_too_large")
    if not data:
        raise AssetRejectedError("empty_file")

    try:
        # Image.open only parses the header; pixel data is decoded by load().
        img = Image.open(io.BytesIO(data), formats=ALLOWED_FORMATS)
        # Decompression-bomb guard: reject by header dimensions BEFORE decoding.
        if max(img.size) > s.max_image_side_px:
            raise AssetRejectedError("image_too_large")
        img.load()
    except AssetRejectedError:
        raise
    except Image.DecompressionBombError:
        raise AssetRejectedError("image_too_large") from None
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError):
        raise AssetRejectedError("unsupported_format") from None

    mode = "RGBA" if img.mode in ("RGBA", "LA", "P", "PA") else "RGB"
    out = io.BytesIO()
    img.convert(mode).save(out, format="PNG", optimize=True)
    return SanitizedImage(png=out.getvalue(), width=img.width, height=img.height)


def clean_filename(name: str | None) -> str:
    base = (name or "upload").replace("\\", "/").rsplit("/", 1)[-1]
    base = "".join(ch for ch in base if unicodedata.category(ch)[0] != "C").strip()
    return (base or "upload")[:255]


def create_asset(
    db: Session, storage: Storage, principal: Principal, data: bytes, filename: str | None
) -> Asset:
    img = sanitize_image(data)
    key = f"{uuid.uuid4().hex}.png"
    storage.put(key, img.png)
    asset = Asset(
        original_filename=clean_filename(filename),
        content_type="image/png",
        width_px=img.width,
        height_px=img.height,
        size_bytes=len(img.png),
        sha256=hashlib.sha256(img.png).hexdigest(),
        storage_key=key,
        **owner_fields(principal),
    )
    db.add(asset)
    db.flush()
    return asset
