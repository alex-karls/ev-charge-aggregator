from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

from app.application.use_cases import HandleReservationRequestedUseCase
from app.domain.events import ReservationRequested

_PATCH = "app.infrastructure.adapters.get_adapter"


def _event(
    reservation_id: int = 99,
    point_id: int = 42,
    provider_id: str = "1",
) -> ReservationRequested:
    return ReservationRequested(
        reservation_id=reservation_id,
        point_id=point_id,
        provider_id=provider_id,
        account_id="usr_abc123",
        reservation_start_time=datetime(2026, 6, 10, 10, 0, tzinfo=timezone.utc),
        reservation_end_time=datetime(2026, 6, 10, 12, 0, tzinfo=timezone.utc),
    )


def _run(endpoint_repo, reserve_return=None, reserve_raises=None) -> bool:
    adapter = MagicMock()
    if reserve_raises:
        adapter.reserve.side_effect = reserve_raises
    else:
        adapter.reserve.return_value = reserve_return or {
            "reservation_end_time": "2026-06-10T12:00:00+00:00"
        }

    uc = HandleReservationRequestedUseCase(endpoint_repo)

    with patch(_PATCH, return_value=adapter):
        return uc.execute(_event())


def test_returns_true_on_provider_success(endpoint_repo) -> None:
    assert _run(endpoint_repo) is True


def test_returns_false_on_provider_error(endpoint_repo) -> None:
    assert _run(endpoint_repo, reserve_raises=Exception("provider refused")) is False


def test_returns_false_for_unknown_provider(endpoint_repo) -> None:
    uc = HandleReservationRequestedUseCase(endpoint_repo)
    assert uc.execute(_event(provider_id="999")) is False


def test_adapter_receives_correct_point_and_duration(endpoint_repo) -> None:
    adapter = MagicMock()
    adapter.reserve.return_value = {}
    uc = HandleReservationRequestedUseCase(endpoint_repo)

    with patch(_PATCH, return_value=adapter):
        uc.execute(_event(point_id=77))

    adapter.reserve.assert_called_once()
    _, kwargs = adapter.reserve.call_args
    assert kwargs["point_id"] == 77
    assert kwargs["minutes"] == 120


def test_account_id_is_string(endpoint_repo) -> None:
    event = _event()
    assert isinstance(event.account_id, str)
    assert event.account_id == "usr_abc123"
