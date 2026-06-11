"""exclusion constraint: no overlapping active reservations per point

Concurrency-safe guard: two simultaneous overlapping requests can both pass
the in-memory check, but the second insert is rejected by Postgres.

Revision ID: 20260611_0003
Revises: 20260611_0002
Create Date: 2026-06-11

"""

from typing import Sequence, Union

from alembic import op

revision: str = "20260611_0003"
down_revision: Union[str, None] = "20260611_0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

CONSTRAINT_NAME = "reservations_no_overlap"


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")
    op.execute(
        f"""
        ALTER TABLE reservations
        ADD CONSTRAINT {CONSTRAINT_NAME}
        EXCLUDE USING gist (
            point_id WITH =,
            tstzrange(reservation_start_time, reservation_end_time) WITH &&
        )
        WHERE (status IN ('requested', 'confirmed'))
        """
    )


def downgrade() -> None:
    op.execute(f"ALTER TABLE reservations DROP CONSTRAINT {CONSTRAINT_NAME}")
