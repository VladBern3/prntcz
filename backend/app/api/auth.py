"""Session and account endpoints."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Response, status
from pydantic import BaseModel, EmailStr, Field, model_validator

from app.api.deps import (
    DB,
    CurrentPrincipal,
    OptionalPrincipal,
    clear_session_cookie,
    set_session_cookie,
)
from app.core.authz import Principal
from app.core.config import get_settings
from app.core.permissions import permissions
from app.core.security import verify_password
from app.models import Role, User
from app.services import identity, retention

router = APIRouter(prefix="/auth", tags=["auth"])


class Me(BaseModel):
    role: Role
    email: str | None = None
    # What the UI may show; the API checks every request itself (app/core/permissions.py).
    permissions: list[str] = []

    @model_validator(mode="after")
    def _fill_permissions(self) -> "Me":
        self.permissions = sorted(permissions(self.role))
        return self


class Credentials(BaseModel):
    email: EmailStr
    password: Annotated[str, Field(min_length=8, max_length=128)]


def _me(db: DB, principal: Principal) -> Me:
    email = db.get(User, principal.user_id).email if principal.user_id else None
    return Me(role=principal.role, email=email)


@router.post("/guest", response_model=Me)
def ensure_guest_session(db: DB, response: Response, principal: OptionalPrincipal) -> Me:
    """Idempotent: returns the current identity, or starts a guest session."""
    if principal is not None:
        return _me(db, principal)
    _, token = identity.create_session(db)
    db.commit()
    set_session_cookie(response, token, get_settings().guest_session_ttl_days)
    return Me(role=Role.GUEST)


@router.get("/me", response_model=Me)
def me(db: DB, principal: CurrentPrincipal) -> Me:
    return _me(db, principal)


@router.post("/register", response_model=Me, status_code=status.HTTP_201_CREATED)
def register(body: Credentials, db: DB, response: Response, principal: OptionalPrincipal) -> Me:
    try:
        token = identity.register(db, body.email, body.password, principal)
    except identity.EmailTakenError:
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered") from None
    db.commit()
    set_session_cookie(response, token, get_settings().user_session_ttl_days)
    return Me(role=Role.USER, email=body.email.lower())


@router.post("/login", response_model=Me)
def login(body: Credentials, db: DB, response: Response, principal: OptionalPrincipal) -> Me:
    try:
        token = identity.login(db, body.email, body.password, principal)
    except identity.InvalidCredentialsError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password") from None
    db.commit()
    set_session_cookie(response, token, get_settings().user_session_ttl_days)
    new = identity.resolve_session(db, token)
    assert new is not None
    return _me(db, new)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(db: DB, response: Response, principal: CurrentPrincipal) -> None:
    identity.logout(db, principal)
    db.commit()
    clear_session_cookie(response)


class EraseRequest(BaseModel):
    # Signed-in customers confirm with their password; guests have none.
    password: Annotated[str | None, Field(max_length=128)] = None


class EraseResult(BaseModel):
    deleted: dict[str, int]


@router.post("/erase", response_model=EraseResult)
def erase_my_data(
    body: EraseRequest, db: DB, response: Response, principal: CurrentPrincipal
) -> EraseResult:
    """ "Delete my data" (GDPR erasure): designs, uploads, chats, quotes, contact requests and,
    for a signed-in customer, the account itself. Irreversible."""
    if principal.user_id is not None:
        user = db.get(User, principal.user_id)
        if not verify_password(body.password or "", user.password_hash if user else None):
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Password required")
    try:
        counts = retention.erase(db, principal)
    except retention.EraseRefused:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, "Admin accounts are removed by the operator"
        ) from None
    clear_session_cookie(response)
    return EraseResult(deleted=dict(counts))
