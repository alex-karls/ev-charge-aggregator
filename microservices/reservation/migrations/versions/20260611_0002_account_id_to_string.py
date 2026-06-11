"""account_id integer -> string (accounts uses usr_<uuid> ids)

Revision ID: 20260611_0002
Revises: 20260601_0001
Create Date: 2026-06-11

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20260611_0002"
down_revision: Union[str, None] = "20260601_0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "reservations",
        "account_id",
        existing_type=sa.Integer(),
        type_=sa.String(length=40),
        existing_nullable=False,
        postgresql_using="account_id::varchar",
    )


def downgrade() -> None:
    op.alter_column(
        "reservations",
        "account_id",
        existing_type=sa.String(length=40),
        type_=sa.Integer(),
        existing_nullable=False,
        postgresql_using="account_id::integer",
    )
