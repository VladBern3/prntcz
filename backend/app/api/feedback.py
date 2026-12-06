"""Feedback form. WhatsApp consent is explicit and timestamped; the M7 WhatsApp tool may
contact only people who gave it."""

import re
from datetime import UTC, datetime
from typing import Annotated, Self

from fastapi import APIRouter, status
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

from app.api.deps import DB, OptionalPrincipal
from app.models import Feedback

router = APIRouter(prefix="/feedback", tags=["feedback"])

# E.164: "+" and 8-15 digits. Spaces/dashes are stripped first.
_E164 = re.compile(r"^\+[1-9]\d{7,14}$")


class FeedbackIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: Annotated[str, Field(min_length=1, max_length=120)]
    email: EmailStr
    phone: str | None = None
    message: Annotated[str, Field(min_length=5, max_length=5000)]
    whatsapp_consent: bool = False

    @field_validator("phone")
    @classmethod
    def normalize_phone(cls, v: str | None) -> str | None:
        if not v:
            return None
        v = re.sub(r"[\s\-()]", "", v)
        if not _E164.match(v):
            raise ValueError("phone must be in international format, e.g. +420123456789")
        return v

    @model_validator(mode="after")
    def consent_needs_phone(self) -> Self:
        if self.whatsapp_consent and not self.phone:
            raise ValueError("whatsapp_consent requires a phone number")
        return self


class FeedbackAck(BaseModel):
    id: int


@router.post("", response_model=FeedbackAck, status_code=status.HTTP_201_CREATED)
def submit(body: FeedbackIn, db: DB, principal: OptionalPrincipal) -> FeedbackAck:
    fb = Feedback(
        session_id=principal.session_id if principal else None,
        name=body.name,
        email=str(body.email),
        phone=body.phone,
        message=body.message,
        whatsapp_consent=body.whatsapp_consent,
        consent_at=datetime.now(UTC) if body.whatsapp_consent else None,
    )
    db.add(fb)
    db.commit()
    return FeedbackAck(id=fb.id)
