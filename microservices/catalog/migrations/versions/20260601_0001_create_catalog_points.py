"""create catalog_points table

Revision ID: 20260601_0001
Revises:
Create Date: 2026-06-01

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20260601_0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "catalog_points",
        sa.Column("catalog_id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("point_id", sa.Integer(), nullable=False),
        sa.Column("provider_id", sa.Integer(), nullable=False),
        sa.Column("lon", sa.Float(), nullable=False),
        sa.Column("lat", sa.Float(), nullable=False),
        sa.Column("location_name", sa.String(length=255), nullable=False),
        sa.Column("address", sa.Text(), nullable=False),
        sa.Column("connector_type", sa.String(length=64), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("last_update", sa.DateTime(timezone=True), nullable=True),
        sa.Column("capacity", sa.Integer(), nullable=True),
        sa.Column("kwhprice", sa.Float(), nullable=True),
        sa.Column("provider_name", sa.String(length=255), nullable=False),
        sa.PrimaryKeyConstraint("catalog_id"),
    )
    op.create_index(
        "ix_catalog_points_point_id",
        "catalog_points",
        ["point_id"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("ix_catalog_points_point_id", table_name="catalog_points")
    op.drop_table("catalog_points")
