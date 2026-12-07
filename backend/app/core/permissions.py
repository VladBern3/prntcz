"""Roles -> permissions. The one place that says who may do what.

Endpoints ask for a permission (`require(Permission.X)` in app/api/deps.py), never for a role,
so the split between roles can change here without touching the routes. The frontend gets the
caller's permissions from `/auth/me` and only uses them to show or hide UI; the API decides.
"""

import enum

from app.models import Role


class Permission(enum.StrEnum):
    ADMIN_ACCESS = "admin.access"  # enter the admin area
    ORDERS_VIEW = "orders.view"
    ORDERS_MANAGE = "orders.manage"  # change status, internal note
    CATALOG_MANAGE = "catalog.manage"
    CHATS_VIEW = "chats.view"  # customers' prnter conversations: personal data
    METRICS_VIEW = "metrics.view"
    KNOWLEDGE_MANAGE = "knowledge.manage"
    USERS_VIEW = "users.view"
    ROLES_ASSIGN = "roles.assign"


RANK = {Role.GUEST: 0, Role.USER: 1, Role.WORKER: 2, Role.ADMIN: 3, Role.SUPER_ADMIN: 4}
STAFF = frozenset(r for r, n in RANK.items() if n >= RANK[Role.WORKER])

_WORKER = {
    Permission.ADMIN_ACCESS,
    Permission.ORDERS_VIEW,
    Permission.ORDERS_MANAGE,
}
_ADMIN = _WORKER | {
    Permission.CATALOG_MANAGE,
    Permission.CHATS_VIEW,
    Permission.METRICS_VIEW,
    Permission.KNOWLEDGE_MANAGE,
    Permission.USERS_VIEW,
    Permission.ROLES_ASSIGN,
}

ROLE_PERMISSIONS: dict[Role, frozenset[Permission]] = {
    Role.GUEST: frozenset(),
    Role.USER: frozenset(),
    Role.WORKER: frozenset(_WORKER),
    Role.ADMIN: frozenset(_ADMIN),
    Role.SUPER_ADMIN: frozenset(Permission),
}

# Which roles an actor may give or take away. Admins manage customers and workers; only a super
# admin manages admins and super admins. Nobody changes their own role (see services/users.py).
ASSIGNABLE: dict[Role, frozenset[Role]] = {
    Role.ADMIN: frozenset({Role.USER, Role.WORKER}),
    Role.SUPER_ADMIN: frozenset({Role.USER, Role.WORKER, Role.ADMIN, Role.SUPER_ADMIN}),
}


def permissions(role: Role) -> frozenset[Permission]:
    return ROLE_PERMISSIONS[role]


def has(role: Role, permission: Permission) -> bool:
    return permission in ROLE_PERMISSIONS[role]


def assignable(role: Role) -> frozenset[Role]:
    return ASSIGNABLE.get(role, frozenset()) if has(role, Permission.ROLES_ASSIGN) else frozenset()


def is_staff(role: Role) -> bool:
    return role in STAFF
