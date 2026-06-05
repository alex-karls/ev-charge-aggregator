from datetime import datetime, timedelta, timezone

import pytest

from app.application.use_cases import UpsertPointSnapshotUseCase
from app.domain.events import PointSnapshotUpserted, ReservationConfirmed
from app.domain.enums import PointStatus
from app.domain.errors import PointNotFoundError


def test_reservation_confirmed_sets_status_and_reserved_until(
    upsert_use_case: UpsertPointSnapshotUseCase,
    reservation_confirmed_use_case,
):
    upsert_use_case.execute(
        PointSnapshotUpserted(10, 3, 23.7, 37.9, status="available")
    )
    end_time = datetime.now(timezone.utc) + timedelta(hours=2)

    point = reservation_confirmed_use_case.execute(
        ReservationConfirmed(point_id=10, reservation_end_time=end_time)
    )

    assert point.status == PointStatus.RESERVED
    assert point.reserved_until == end_time


def test_reservation_confirmed_raises_when_point_missing(
    reservation_confirmed_use_case,
):
    with pytest.raises(PointNotFoundError) as exc_info:
        reservation_confirmed_use_case.execute(
            ReservationConfirmed(
                point_id=999,
                reservation_end_time=datetime.now(timezone.utc),
            )
        )

    assert exc_info.value.point_id == 999
