from datetime import datetime, timedelta, timezone

from app.application.use_cases import (
    ReleaseExpiredReservationsUseCase,
    UpsertPointSnapshotUseCase,
)
from app.domain.events import PointSnapshotUpserted, ReservationConfirmed
from app.domain.enums import PointStatus


def test_release_expired_reservations_sets_available(
    upsert_use_case: UpsertPointSnapshotUseCase,
    reservation_confirmed_use_case,
    repository,
):
    upsert_use_case.execute(
        PointSnapshotUpserted(1, 10, 23.7, 37.9, status="available")
    )
    past_end = datetime(2020, 1, 1, 12, 0, tzinfo=timezone.utc)
    reservation_confirmed_use_case.execute(
        ReservationConfirmed(point_id=1, reservation_end_time=past_end)
    )

    release_use_case = ReleaseExpiredReservationsUseCase(repository)
    released = release_use_case.execute(
        now=datetime(2026, 6, 1, 12, 0, tzinfo=timezone.utc)
    )

    assert len(released) == 1
    assert released[0].point_id == 1
    assert released[0].status == PointStatus.AVAILABLE
    assert released[0].reserved_until is None


def test_release_skips_non_expired_reservations(
    upsert_use_case: UpsertPointSnapshotUseCase,
    reservation_confirmed_use_case,
    repository,
):
    upsert_use_case.execute(
        PointSnapshotUpserted(2, 10, 23.8, 38.0, status="available")
    )
    future_end = datetime.now(timezone.utc) + timedelta(hours=5)
    reservation_confirmed_use_case.execute(
        ReservationConfirmed(point_id=2, reservation_end_time=future_end)
    )

    release_use_case = ReleaseExpiredReservationsUseCase(repository)
    released = release_use_case.execute()

    assert released == []
    point = repository.get_by_point_id(2)
    assert point is not None
    assert point.status == PointStatus.RESERVED
    assert point.reserved_until == future_end
