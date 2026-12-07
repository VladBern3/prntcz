"""Registered users and role changes in the admin.

Rules (roles -> permissions: app/core/permissions.py):
- admins give and take user/worker; only a super admin manages admins and super admins;
- nobody changes their own role, so the last super admin cannot lock everyone out;
- every change is audit-logged. The role is read from the database on every request, so a change
  applies to the user's open sessions immediately.
"""

import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.authz import Principal
from app.core.permissions import assignable
from app.models import AuditEvent, AuthSession, Role, User
from app.schemas.users import UserList, UserOut

RANK_ORDER = [Role.SUPER_ADMIN, Role.ADMIN, Role.WORKER, Role.USER]


class RoleChangeError(Exception):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def _can_manage(actor: Principal, target: User) -> bool:
    return target.id != actor.user_id and target.role in assignable(actor.role)


def _last_login():
    return (
        select(func.max(AuthSession.created_at))
        .where(AuthSession.user_id == User.id)
        .scalar_subquery()
        .label("last_login")
    )


def _out(actor: Principal, u: User, last_login) -> UserOut:
    return UserOut(
        id=u.id,
        email=u.email,
        role=u.role.value,  # type: ignore[arg-type]
        created_at=u.created_at,
        last_login=last_login,
        manageable=_can_manage(actor, u),
    )


def get_user(db: Session, actor: Principal, user_id: uuid.UUID) -> UserOut | None:
    row = db.execute(select(User, _last_login()).where(User.id == user_id)).first()
    return _out(actor, *row) if row else None


def list_users(
    db: Session, actor: Principal, q: str | None = None, role: Role | None = None, limit: int = 100
) -> UserList:
    cond = []
    if q and q.strip():
        cond.append(User.email.ilike(f"%{q.strip().lower()}%"))
    if role is not None:
        cond.append(User.role == role)
    total = db.scalar(select(func.count()).select_from(User).where(*cond)) or 0
    rows = db.execute(
        select(User, _last_login()).where(*cond).order_by(User.created_at.desc()).limit(limit)
    ).all()
    return UserList(
        items=[_out(actor, u, ll) for u, ll in rows],
        total=total,
        assignable_roles=[r.value for r in RANK_ORDER if r in assignable(actor.role)],  # type: ignore[misc]
    )


def change_role(db: Session, actor: Principal, user_id: uuid.UUID, role: Role) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise LookupError(user_id)
    if user.id == actor.user_id:
        raise RoleChangeError("own_role")
    allowed = assignable(actor.role)
    if user.role not in allowed or role not in allowed:
        raise RoleChangeError("not_allowed")
    if user.role is role:
        return user
    old, user.role = user.role, role
    db.add(
        AuditEvent(
            actor_user_id=actor.user_id,
            action="user.role_changed",
            target=f"user:{user.id}",
            data={"from": old.value, "to": role.value},
        )
    )
    db.commit()
    return user
