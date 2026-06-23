"""catalog_points.provider_id integer -> string

Revision ID: 20260611_0004
Revises: 20260611_0003
Create Date: 2026-06-11

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20260611_0004"
down_revision: Union[str, None] = "20260611_0003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "catalog_points",
        "provider_id",
        existing_type=sa.Integer(),
        type_=sa.String(length=40),
        existing_nullable=False,
        postgresql_using="provider_id::text",
    )


def downgrade() -> None:
    op.alter_column(
        "catalog_points",
        "provider_id",
        existing_type=sa.String(length=40),
        type_=sa.Integer(),
        existing_nullable=False,
        postgresql_using="provider_id::integer",
    )
