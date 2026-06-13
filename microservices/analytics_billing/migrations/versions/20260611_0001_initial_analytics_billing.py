"""initial analytics_billing tables

Revision ID: 20260611_0001
Revises:
Create Date: 2026-06-11

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20260611_0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "analytics",
        sa.Column("analytics_id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("provider_id", sa.Integer(), nullable=False),
        sa.Column("point_id", sa.Integer(), nullable=False),
        sa.Column("date", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("analytics_id"),
    )
    op.create_index(
        "ix_analytics_provider_id",
        "analytics",
        ["provider_id"],
        unique=False,
    )

    op.create_table(
        "reservations_read_model",
        sa.Column("reservation_id", sa.Integer(), nullable=False),
        sa.Column("point_id", sa.Integer(), nullable=False),
        sa.Column("provider_id", sa.Integer(), nullable=False),
        sa.Column(
            "reservation_start_time",
            sa.DateTime(timezone=True),
            nullable=False,
        ),
        sa.Column(
            "reservation_end_time",
            sa.DateTime(timezone=True),
            nullable=False,
        ),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.PrimaryKeyConstraint("reservation_id"),
    )
    op.create_index(
        "ix_reservations_read_model_provider_id",
        "reservations_read_model",
        ["provider_id"],
        unique=False,
    )

    op.create_table(
        "billing",
        sa.Column("invoice_id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("provider_id", sa.Integer(), nullable=False),
        sa.Column("price", sa.Float(), nullable=False),
        sa.Column("start_time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("end_time", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("invoice_id"),
    )
    op.create_index(
        "ix_billing_provider_id",
        "billing",
        ["provider_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_billing_provider_id", table_name="billing")
    op.drop_table("billing")
    op.drop_index(
        "ix_reservations_read_model_provider_id",
        table_name="reservations_read_model",
    )
    op.drop_table("reservations_read_model")
    op.drop_index("ix_analytics_provider_id", table_name="analytics")
    op.drop_table("analytics")
