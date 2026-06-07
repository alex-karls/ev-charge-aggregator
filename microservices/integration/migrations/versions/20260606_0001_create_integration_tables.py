"""create integration tables

Revision ID: 20260606_0001
Revises:
Create Date: 2026-06-06

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "20260606_0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "api_info",
        sa.Column("endpoint_id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("api_key", sa.String(length=512), nullable=False),
        sa.Column("api_base_url", sa.String(length=512), nullable=False),
        sa.Column("endpoint_name", sa.String(length=128), nullable=False),
        sa.Column("provider_id", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("endpoint_id"),
    )
    op.create_index("ix_api_info_provider_id", "api_info", ["provider_id"], unique=True)

    op.create_table(
        "endpoint_parameters",
        sa.Column("param_id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("endpoint_id", sa.Integer(), nullable=False),
        sa.Column("param_name", sa.String(length=128), nullable=False),
        sa.Column("param_type", sa.String(length=32), nullable=False),
        sa.Column("required", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.ForeignKeyConstraint(["endpoint_id"], ["api_info.endpoint_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("param_id"),
    )

    op.create_table(
        "endpoint_cache",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("endpoint_id", sa.Integer(), nullable=False),
        sa.Column("endpoint_name", sa.String(length=128), nullable=False),
        sa.Column("last_attempt", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_successful_sync", sa.DateTime(timezone=True), nullable=True),
        sa.Column("response_code", sa.Integer(), nullable=True),
        sa.Column("message", sa.Text(), nullable=False, server_default=""),
        sa.Column("last_payload", postgresql.JSONB(), nullable=True),
        sa.Column("last_payload_hash", sa.String(length=64), nullable=True),
        sa.ForeignKeyConstraint(["endpoint_id"], ["api_info.endpoint_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("endpoint_id"),
    )


def downgrade() -> None:
    op.drop_table("endpoint_cache")
    op.drop_table("endpoint_parameters")
    op.drop_index("ix_api_info_provider_id", table_name="api_info")
    op.drop_table("api_info")
