"""Request dependencies: DB session and the authenticated principal."""

from typing import Annotated

from fastapi import Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.core.authz import Principal
from app.core.config import get_settings
from app.core.permissions import Permission
from app.db import get_session
from app.services import identity

DB = Annotated[Session, Depends(get_session)]


def set_session_cookie(response: Response, token: str, max_age_days: int) -> None:
    s = get_settings()
    response.set_cookie(
        s.session_cookie_name,
        token,
        max_age=max_age_days * 86400,
        httponly=True,
        secure=s.secure_cookies,
        samesite="lax",
        path="/",
    )


def clear_session_cookie(response: Response) -> None:
    s = get_settings()
    response.delete_cookie(s.session_cookie_name, path="/", secure=s.secure_cookies)


def optional_principal(request: Request, db: DB) -> Principal | None:
    return identity.resolve_session(db, request.cookies.get(get_settings().session_cookie_name))


def current_principal(
    principal: Annotated[Principal | None, Depends(optional_principal)],
) -> Principal:
    if principal is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Session required")
    return principal


def require(permission: Permission):
    """Dependency: the caller must hold `permission` (roles -> permissions: core/permissions)."""

    def dep(principal: Annotated[Principal, Depends(current_principal)]) -> Principal:
        if not principal.can(permission):
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Not allowed")
        return principal

    return dep


CurrentPrincipal = Annotated[Principal, Depends(current_principal)]
OptionalPrincipal = Annotated[Principal | None, Depends(optional_principal)]
OrdersViewer = Annotated[Principal, Depends(require(Permission.ORDERS_VIEW))]
OrdersManager = Annotated[Principal, Depends(require(Permission.ORDERS_MANAGE))]
CatalogManager = Annotated[Principal, Depends(require(Permission.CATALOG_MANAGE))]
ChatsViewer = Annotated[Principal, Depends(require(Permission.CHATS_VIEW))]
MetricsViewer = Annotated[Principal, Depends(require(Permission.METRICS_VIEW))]
KnowledgeManager = Annotated[Principal, Depends(require(Permission.KNOWLEDGE_MANAGE))]
UsersViewer = Annotated[Principal, Depends(require(Permission.USERS_VIEW))]
RolesAssigner = Annotated[Principal, Depends(require(Permission.ROLES_ASSIGN))]
