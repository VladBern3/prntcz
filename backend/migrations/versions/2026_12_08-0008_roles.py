"""roles: customer -> user, add worker and super_admin

Revision ID: 0008
Revises: 0007
Create Date: 2026-12-08

"""

from collections.abc import Sequence

from alembic import op

revision: str = "0008"
down_revision: str | Sequence[str] | None = "0007"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("ALTER TYPE user_role RENAME VALUE 'customer' TO 'user'")
    # ADD VALUE cannot be used inside the transaction that adds it: commit first.
    with op.get_context().autocommit_block():
        op.execute("ALTER TYPE user_role ADD VALUE IF NOT EXISTS 'worker' BEFORE 'admin'")
        op.execute("ALTER TYPE user_role ADD VALUE IF NOT EXISTS 'super_admin' AFTER 'admin'")


def downgrade() -> None:
    # Postgres cannot drop enum values: map the new roles to the nearest old one.
    op.execute("UPDATE users SET role = 'user' WHERE role = 'worker'")
    op.execute("UPDATE users SET role = 'admin' WHERE role = 'super_admin'")
    op.execute("ALTER TYPE user_role RENAME VALUE 'user' TO 'customer'")
