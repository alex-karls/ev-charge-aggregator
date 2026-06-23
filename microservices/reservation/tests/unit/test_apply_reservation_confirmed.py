from datetime import datetime, timedelta, timezone

import pytest

from app.application.use_cases import (
    ApplyReservationConfirmedUseCase,
    CreateReservationInput,
    CreateReservationUseCase,
)
from app.domain.enums import ReservationStatus
from app.domain.errors import (
    InvalidReservationStatusTransitionError,
    ReservationNotFoundError,
)


def _create(
    use_case: CreateReservationUseCase,
    start: datetime,
    end: datetime,
) -> int:
    result = use_case.execute(
        CreateReservationInput(
            point_id=10,
            provider_id="2",
            account_id="usr_3",
            reservation_start_time=start,
            reservation_end_time=end,
        )
    )
    return result.reservation_id


def test_apply_confirmed_updates_status(
    create_reservation_use_case: CreateReservationUseCase,
    repository,
) -> None:
    start = datetime(2026, 6, 1, 10, 0, tzinfo=timezone.utc)
    end = start + timedelta(hours=1)
    reservation_id = _create(create_reservation_use_case, start, end)

    apply = ApplyReservationConfirmedUseCase(repository)
    updated = apply.execute(reservation_id)

    assert updated.status == ReservationStatus.CONFIRMED
    assert updated.reservation_id == reservation_id

    event = updated.to_added_event()
    assert event.status == "confirmed"
    assert event.provider_id == "2"


def test_apply_confirmed_raises_when_missing(repository) -> None:
    apply = ApplyReservationConfirmedUseCase(repository)
    with pytest.raises(ReservationNotFoundError):
        apply.execute(99)


def test_apply_confirmed_raises_when_not_requested(
    create_reservation_use_case: CreateReservationUseCase,
    repository,
) -> None:
    start = datetime(2026, 6, 1, 10, 0, tzinfo=timezone.utc)
    end = start + timedelta(hours=1)
    reservation_id = _create(create_reservation_use_case, start, end)
    reservation = repository.get_by_reservation_id(reservation_id)
    assert reservation is not None
    reservation.confirm()
    repository.save(reservation)

    apply = ApplyReservationConfirmedUseCase(repository)
    with pytest.raises(InvalidReservationStatusTransitionError):
        apply.execute(reservation_id)
