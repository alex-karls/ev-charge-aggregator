"""drop reserved_until from catalog_points

Revision ID: 20260611_0003
Revises: 20260603_0002
Create Date: 2026-06-11

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20260611_0003"
down_revision: Union[str, None] = "20260603_0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_column("catalog_points", "reserved_until")


def downgrade() -> None:
    op.add_column(
        "catalog_points",
        sa.Column("reserved_until", sa.DateTime(timezone=True), nullable=True),
    )
