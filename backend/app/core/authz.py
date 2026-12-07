"""Authorization primitives shared by API routes, the agent's tools (M4) and MCP (M7).

Identity always comes from the verified session cookie — never from request bodies or
model-generated arguments.
"""

import uuid
from dataclasses import dataclass

from fastapi import HTTPException, status

from app.core.permissions import Permission, has
from app.models import Role
from app.models.content import OwnedMixin


@dataclass(frozen=True, slots=True)
class Principal:
    session_id: uuid.UUID
    user_id: uuid.UUID | None
    role: Role

    def can(self, permission: Permission) -> bool:
        return has(self.role, permission)


def not_found() -> HTTPException:
    return HTTPException(status.HTTP_404_NOT_FOUND, "Not found")


def is_owner(resource: OwnedMixin, principal: Principal) -> bool:
    if resource.owner_user_id is not None:
        return resource.owner_user_id == principal.user_id
    return resource.owner_session_id == principal.session_id


def ensure_owner[T: OwnedMixin](resource: T | None, principal: Principal) -> T:
    """Return the resource if the caller owns it; otherwise 404 (do not reveal existence)."""
    if resource is None or not is_owner(resource, principal):
        raise not_found()
    return resource


def owner_fields(principal: Principal) -> dict:
    return {"owner_session_id": principal.session_id, "owner_user_id": principal.user_id}
