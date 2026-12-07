"""Allow embroidery on every t-shirt print area (owner decision, M3).

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-07
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0004"
down_revision: str | Sequence[str] | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        """
        UPDATE print_areas SET methods = ARRAY['print', 'embroidery']
        WHERE product_id = (SELECT id FROM products WHERE slug = 'classic-tshirt')
          AND code IN ('front', 'back')
        """
    )


def downgrade() -> None:
    op.execute(
        """
        UPDATE print_areas SET methods = ARRAY['print']
        WHERE product_id = (SELECT id FROM products WHERE slug = 'classic-tshirt')
          AND code IN ('front', 'back')
        """
    )
