from datetime import datetime, timedelta, timezone

from app.application.use_cases import ApplyReservationAddedUseCase, GetReservationsInput
from app.domain.enums import ReservationStatus
from app.domain.events import ReservationAdded
from app.domain.value_objects import TimeWindow


def _june_window() -> TimeWindow:
    return TimeWindow(
        from_=datetime(2026, 6, 1, 0, 0, tzinfo=timezone.utc),
        to=datetime(2026, 7, 1, 0, 0, tzinfo=timezone.utc),
    )


def _reservation(
    reservation_id: int,
    *,
    provider_id: str = "2",
    status: str = "confirmed",
    start: datetime | None = None,
) -> ReservationAdded:
    start_time = start or datetime(2026, 6, 15, 10, 0, tzinfo=timezone.utc)
    end_time = start_time + timedelta(hours=1)
    return ReservationAdded(
        reservation_id=reservation_id,
        point_id=10,
        provider_id=provider_id,
        reservation_start_time=start_time,
        reservation_end_time=end_time,
        status=status,
    )


def test_get_reservations_filters_by_provider_period_and_status(
    apply_reservation_added_use_case: ApplyReservationAddedUseCase,
    get_reservations_use_case,
):
    apply_reservation_added_use_case.execute(_reservation(1, provider_id="2", status="confirmed"))
    apply_reservation_added_use_case.execute(_reservation(2, provider_id="2", status="failed"))
    apply_reservation_added_use_case.execute(_reservation(3, provider_id="3", status="confirmed"))
    apply_reservation_added_use_case.execute(
        _reservation(
            4,
            provider_id="2",
            status="confirmed",
            start=datetime(2026, 5, 1, 10, 0, tzinfo=timezone.utc),
        )
    )

    rows = get_reservations_use_case.execute(
        GetReservationsInput(
            period=_june_window(),
            provider_id="2",
            status=ReservationStatus.CONFIRMED,
        )
    )

    assert len(rows) == 1
    assert rows[0].reservation_id == 1


def test_get_reservations_without_filters_returns_all(
    apply_reservation_added_use_case: ApplyReservationAddedUseCase,
    get_reservations_use_case,
):
    apply_reservation_added_use_case.execute(_reservation(1))
    apply_reservation_added_use_case.execute(_reservation(2, status="failed"))

    rows = get_reservations_use_case.execute(GetReservationsInput())

    assert len(rows) == 2
