from datetime import datetime, timedelta, timezone

import pytest

from app.application.use_cases import (
    CreateReservationInput,
    CreateReservationUseCase,
    GetReservationByIdUseCase,
)
from app.domain.errors import ReservationNotFoundError


def test_get_by_id_returns_reservation(
    create_reservation_use_case: CreateReservationUseCase,
    repository,
) -> None:
    start = datetime(2026, 6, 1, 10, 0, tzinfo=timezone.utc)
    end = start + timedelta(hours=1)
    created = create_reservation_use_case.execute(
        CreateReservationInput(
            point_id=10,
            provider_id=2,
            account_id="usr_3",
            reservation_start_time=start,
            reservation_end_time=end,
        )
    ).reservation

    get = GetReservationByIdUseCase(repository)
    found = get.execute(created.reservation_id)

    assert found.reservation_id == created.reservation_id
    assert found.point_id == 10


def test_get_by_id_raises_when_missing(repository) -> None:
    get = GetReservationByIdUseCase(repository)
    with pytest.raises(ReservationNotFoundError) as exc_info:
        get.execute(99)
    assert exc_info.value.reservation_id == 99
