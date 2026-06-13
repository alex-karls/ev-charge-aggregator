import pytest

from app.application.use_cases import UpsertPointSnapshotUseCase
from app.domain.events import PointSnapshotUpserted, ReservationAdded
from app.domain.enums import PointStatus
from app.domain.errors import PointNotFoundError


def test_reservation_added_confirmed_sets_status_reserved(
    upsert_use_case: UpsertPointSnapshotUseCase,
    reservation_added_use_case,
):
    upsert_use_case.execute(
        PointSnapshotUpserted(10, 3, 23.7, 37.9, status="available")
    )

    point = reservation_added_use_case.execute(
        ReservationAdded(point_id=10, status="confirmed")
    )

    assert point is not None
    assert point.status == PointStatus.RESERVED


def test_reservation_added_failed_is_no_op(
    upsert_use_case: UpsertPointSnapshotUseCase,
    reservation_added_use_case,
    repository,
):
    upsert_use_case.execute(
        PointSnapshotUpserted(10, 3, 23.7, 37.9, status="available")
    )

    point = reservation_added_use_case.execute(
        ReservationAdded(point_id=10, status="failed")
    )

    assert point is None
    stored = repository.get_by_point_id(10)
    assert stored is not None
    assert stored.status == PointStatus.AVAILABLE


def test_reservation_added_confirmed_raises_when_point_missing(
    reservation_added_use_case,
):
    with pytest.raises(PointNotFoundError) as exc_info:
        reservation_added_use_case.execute(
            ReservationAdded(point_id=999, status="confirmed")
        )

    assert exc_info.value.point_id == 999
