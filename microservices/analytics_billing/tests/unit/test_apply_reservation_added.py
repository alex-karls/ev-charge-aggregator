from datetime import datetime, timezone

from app.domain.enums import ReservationStatus
from app.domain.events import ReservationAdded


def test_apply_reservation_added_persists_read_model(
    apply_reservation_added_use_case,
    reservation_repository,
):
    start = datetime(2026, 6, 15, 10, 0, tzinfo=timezone.utc)
    end = datetime(2026, 6, 15, 11, 0, tzinfo=timezone.utc)

    row = apply_reservation_added_use_case.execute(
        ReservationAdded(
            reservation_id=7,
            point_id=10,
            provider_id="2",
            reservation_start_time=start,
            reservation_end_time=end,
            status="confirmed",
        )
    )

    assert row.reservation_id == 7
    assert row.status == ReservationStatus.CONFIRMED
    assert len(reservation_repository.list_all()) == 1


def test_apply_reservation_added_stores_failed_outcome(
    apply_reservation_added_use_case,
):
    start = datetime(2026, 6, 15, 10, 0, tzinfo=timezone.utc)
    end = datetime(2026, 6, 15, 11, 0, tzinfo=timezone.utc)

    row = apply_reservation_added_use_case.execute(
        ReservationAdded(
            reservation_id=8,
            point_id=10,
            provider_id="2",
            reservation_start_time=start,
            reservation_end_time=end,
            status="failed",
        )
    )

    assert row.status == ReservationStatus.FAILED
