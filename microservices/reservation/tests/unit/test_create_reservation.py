from datetime import datetime, timedelta, timezone

import pytest

from app.application.use_cases import CreateReservationInput, CreateReservationUseCase
from app.api.schemas import ReservationResponse
from app.domain.enums import ReservationStatus
from app.domain.errors import ActiveUserReservationError, ReservationOverlapError


def _times(hour: int = 10, hours: int = 1) -> tuple[datetime, datetime]:
    start = datetime(2026, 12, 1, hour, 0, tzinfo=timezone.utc)
    return start, start + timedelta(hours=hours)


def _input(
    start: datetime,
    end: datetime,
    *,
    point_id: int = 10,
    provider_id: str = "2",
    account_id: str = "usr_3",
) -> CreateReservationInput:
    return CreateReservationInput(
        point_id=point_id,
        provider_id=provider_id,
        account_id=account_id,
        reservation_start_time=start,
        reservation_end_time=end,
    )


def test_create_reservation_saves_requested(
    create_reservation_use_case: CreateReservationUseCase,
) -> None:
    start, end = _times()
    reservation = create_reservation_use_case.execute(_input(start, end))

    assert reservation.status == ReservationStatus.REQUESTED
    assert reservation.reservation_id == 1
    assert reservation.point_id == 10
    assert reservation.reservation_end_time == end


def test_create_rejects_overlapping_requested_on_same_point(
    create_reservation_use_case: CreateReservationUseCase,
) -> None:
    start, end = _times()
    create_reservation_use_case.execute(_input(start, end))

    overlap_start = start + timedelta(minutes=30)
    overlap_end = end + timedelta(hours=1)
    with pytest.raises(ReservationOverlapError) as exc_info:
        create_reservation_use_case.execute(_input(overlap_start, overlap_end))

    assert exc_info.value.conflicting_reservation_id == 1


def test_create_allows_adjacent_windows(
    create_reservation_use_case: CreateReservationUseCase,
) -> None:
    start, end = _times()
    create_reservation_use_case.execute(_input(start, end))

    result = create_reservation_use_case.execute(
        _input(end, end + timedelta(hours=1), account_id="usr_4"),
    )
    assert result.reservation_id == 2


def test_failed_reservation_does_not_block_new_one(
    create_reservation_use_case: CreateReservationUseCase,
    repository,
) -> None:
    start, end = _times()
    first = create_reservation_use_case.execute(_input(start, end))
    first.fail()
    repository.save(first)

    reservation = create_reservation_use_case.execute(
        _input(start, end, account_id="usr_4"),
    )
    assert reservation.status == ReservationStatus.REQUESTED


def test_naive_reservation_times_are_interpreted_as_local_timezone(
    monkeypatch,
    create_reservation_use_case: CreateReservationUseCase,
) -> None:
    monkeypatch.setenv("TZ", "Europe/Athens")
    start = datetime(2026, 6, 1, 10, 0)
    end = datetime(2026, 6, 1, 11, 0)

    reservation = create_reservation_use_case.execute(_input(start, end))

    assert reservation.reservation_start_time == datetime(
        2026, 6, 1, 7, 0, tzinfo=timezone.utc
    )


def test_reservation_response_serializes_times_in_local_timezone(monkeypatch) -> None:
    monkeypatch.setenv("TZ", "Europe/Athens")
    start = datetime(2026, 6, 1, 10, 0, tzinfo=timezone.utc)
    end = datetime(2026, 6, 1, 11, 0, tzinfo=timezone.utc)

    response = ReservationResponse(
        reservation_id=1,
        point_id=10,
        provider_id="2",
        account_id="usr_3",
        reservation_start_time=start,
        reservation_end_time=end,
        status=ReservationStatus.REQUESTED,
    )

    body = response.model_dump(mode="json")

    assert body["reservation_start_time"] == "2026-06-01T13:00:00+03:00"
    assert body["reservation_end_time"] == "2026-06-01T14:00:00+03:00"


def test_create_rejects_second_point_when_user_has_active_confirmed(
    create_reservation_use_case: CreateReservationUseCase,
    apply_confirmed_use_case,
) -> None:
    start, end = _times()
    first = create_reservation_use_case.execute(_input(start, end, point_id=10))
    apply_confirmed_use_case.execute(first.reservation_id)

    with pytest.raises(ActiveUserReservationError) as exc_info:
        create_reservation_use_case.execute(
            _input(start, end, point_id=20, account_id="usr_3"),
        )

    assert exc_info.value.conflicting_reservation_id == 1


def test_create_allows_new_reservation_after_confirmed_window_ended(
    create_reservation_use_case: CreateReservationUseCase,
    apply_confirmed_use_case,
) -> None:
    start = datetime(2026, 6, 1, 10, 0, tzinfo=timezone.utc)
    end = start + timedelta(hours=1)
    first = create_reservation_use_case.execute(_input(start, end, point_id=10))
    apply_confirmed_use_case.execute(first.reservation_id)

    second = create_reservation_use_case.execute(
        _input(_times()[0], _times()[1], point_id=20, account_id="usr_3"),
    )
    assert second.reservation_id == 2


def test_create_allows_different_users_with_overlapping_times(
    create_reservation_use_case: CreateReservationUseCase,
    apply_confirmed_use_case,
) -> None:
    start, end = _times()
    first = create_reservation_use_case.execute(_input(start, end, point_id=10, account_id="usr_3"))
    apply_confirmed_use_case.execute(first.reservation_id)

    second = create_reservation_use_case.execute(
        _input(start, end, point_id=20, account_id="usr_4"),
    )
    assert second.reservation_id == 2
