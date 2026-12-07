"""Admin: registered users and their roles."""

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel

AssignableRole = Literal["user", "worker", "admin", "super_admin"]


class UserOut(BaseModel):
    id: uuid.UUID
    email: str
    role: AssignableRole
    created_at: datetime
    last_login: datetime | None
    manageable: bool  # the caller may change this user's role


class UserList(BaseModel):
    items: list[UserOut]
    total: int
    assignable_roles: list[AssignableRole]  # roles the caller may give


class RoleChange(BaseModel):
    role: AssignableRole
