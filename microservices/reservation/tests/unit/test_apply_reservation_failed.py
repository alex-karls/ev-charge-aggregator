from datetime import datetime, timedelta, timezone

import pytest

from app.application.use_cases import (
    ApplyReservationFailedUseCase,
    CreateReservationInput,
    CreateReservationUseCase,
)
from app.domain.enums import ReservationStatus
from app.domain.errors import ReservationNotFoundError


def test_apply_failed_updates_status(
    create_reservation_use_case: CreateReservationUseCase,
    repository,
) -> None:
    start = datetime(2026, 6, 1, 10, 0, tzinfo=timezone.utc)
    end = start + timedelta(hours=1)
    result = create_reservation_use_case.execute(
        CreateReservationInput(
            point_id=10,
            provider_id="2",
            account_id="usr_3",
            reservation_start_time=start,
            reservation_end_time=end,
        )
    )
    reservation_id = result.reservation_id

    apply = ApplyReservationFailedUseCase(repository)
    updated = apply.execute(reservation_id)

    assert updated.status == ReservationStatus.FAILED

    event = updated.to_added_event()
    assert event.status == "failed"


def test_apply_failed_raises_when_missing(repository) -> None:
    apply = ApplyReservationFailedUseCase(repository)
    with pytest.raises(ReservationNotFoundError):
        apply.execute(99)
