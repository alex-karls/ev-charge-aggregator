"""provider_id integer -> string on analytics, reservations_read_model, billing

Revision ID: 20260611_0002
Revises: 20260611_0001
Create Date: 2026-06-11

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20260611_0002"
down_revision: Union[str, None] = "20260611_0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_TABLES = ("analytics", "reservations_read_model", "billing")


def upgrade() -> None:
    for table in _TABLES:
        op.alter_column(
            table,
            "provider_id",
            existing_type=sa.Integer(),
            type_=sa.String(length=40),
            existing_nullable=False,
            postgresql_using="provider_id::text",
        )


def downgrade() -> None:
    for table in _TABLES:
        op.alter_column(
            table,
            "provider_id",
            existing_type=sa.String(length=40),
            type_=sa.Integer(),
            existing_nullable=False,
            postgresql_using="provider_id::integer",
        )
