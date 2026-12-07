"""Admin: registered users and role assignment."""

import uuid
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status

from app.api.deps import DB, RolesAssigner, UsersViewer
from app.models import Role
from app.schemas.users import RoleChange, UserList, UserOut
from app.services import users

router = APIRouter(prefix="/admin/users", tags=["admin"])


@router.get("", response_model=UserList)
def list_users(
    db: DB,
    actor: UsersViewer,
    q: Annotated[str | None, Query(max_length=200)] = None,
    role: Annotated[Role | None, Query()] = None,
) -> UserList:
    """Registered accounts (guests have none), newest first, with what the caller may assign."""
    return users.list_users(db, actor, q=q, role=role)


@router.patch("/{user_id}/role", response_model=UserOut)
def change_role(user_id: uuid.UUID, body: RoleChange, db: DB, actor: RolesAssigner) -> UserOut:
    try:
        users.change_role(db, actor, user_id, Role(body.role))
    except LookupError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not found") from None
    except users.RoleChangeError as e:
        raise HTTPException(status.HTTP_403_FORBIDDEN, e.code) from None
    out = users.get_user(db, actor, user_id)
    assert out is not None
    return out
