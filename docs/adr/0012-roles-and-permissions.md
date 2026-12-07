# ADR 0012 — Roles and permissions

- Status: accepted
- Date: 2026-12-08

## Context

Until now there were two stored roles, customer and admin, plus the implicit guest. The owner
wants five roles now — guest, user, worker, admin, super admin — and a tool in the admin to give
a registered user a role. A finer split of what each role may do on the site comes later.

## Decisions

**Roles** (Postgres enum `user_role`, migration 0008): `customer` renamed to `user`; `worker` and
`super_admin` added. `guest` stays implicit (a session without an account) and cannot be given.

**Endpoints check permissions, not roles.** `app/core/permissions.py` is the only map from roles
to permissions (`admin.access`, `orders.view`, `orders.manage`, `catalog.manage`, `chats.view`,
`metrics.view`, `knowledge.manage`, `users.view`, `roles.assign`). Routes depend on
`require(Permission.X)`. A later split of roles changes this map, not the routes.

| Role | Can |
|---|---|
| guest | shop, designer, chat, order (own session) |
| user | the same with an account |
| worker | + admin: orders (view, change status, note) |
| admin | + catalog, prnter chats, metrics, knowledge, users; gives user/worker |
| super admin | everything; also gives and takes admin and super admin |

**Role assignment** (`/admin/users`, `PATCH /admin/users/{id}/role`):
- admins may move users between user and worker; only a super admin touches admins and super
  admins;
- nobody changes their own role, so the last super admin cannot remove themselves;
- every change writes `user.role_changed` (from, to, actor) to the audit log;
- the role is read from the database on every request, so a change applies to open sessions at
  once — no re-login, and a demoted worker loses access immediately.
- The CLI stays the way to create the first super admin (`create-admin --super`) and to fix roles
  without the admin (`set-role`).

**The frontend gets the caller's permissions** in `/auth/me` and uses them only to show or hide
navigation and pages (a worker sees only "Objednávky"); the API decides.

Staff accounts (worker and up) cannot erase themselves by self-service (as before for admins).

## Consequences

- Existing customers become `user`, existing admins stay `admin`; no super admin exists until
  one is made with the CLI (`create-admin you@example.com --super` promotes an existing account).
- Downgrading 0008 maps worker → user and super_admin → admin (Postgres cannot drop enum values).
