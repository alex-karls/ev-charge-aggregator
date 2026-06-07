from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

import pytest

from app.application.use_cases import HandleReservationRequestedUseCase
from app.domain.errors import EndpointNotFoundError
from app.domain.events import ReservationRequested

_PATCH = "app.infrastructure.adapters.get_adapter"


def _event(reservation_id: int = 99, point_id: int = 42, provider_id: int = 1) -> ReservationRequested:
    return ReservationRequested(
        reservation_id=reservation_id,
        point_id=point_id,
        provider_id=provider_id,
        account_id="usr_abc123",
        reservation_start_time=datetime(2026, 6, 10, 10, 0, tzinfo=timezone.utc),
        reservation_end_time=datetime(2026, 6, 10, 12, 0, tzinfo=timezone.utc),
    )


def _run(endpoint_repo, reserve_return=None, reserve_raises=None):
    adapter = MagicMock()
    if reserve_raises:
        adapter.reserve.side_effect = reserve_raises
    else:
        adapter.reserve.return_value = reserve_return or {"reservation_end_time": "2026-06-10T12:00:00+00:00"}

    publisher = MagicMock()
    client = MagicMock()
    uc = HandleReservationRequestedUseCase(endpoint_repo, publisher, client)

    with patch(_PATCH, return_value=adapter):
        uc.execute(_event())

    return adapter, publisher, client


def test_publishes_confirmed_on_provider_success(endpoint_repo):
    _, publisher, _ = _run(endpoint_repo)
    publisher.publish.assert_called_once()
    topic, payload = publisher.publish.call_args[0]
    assert topic == "reservation.confirmed"
    assert payload["reservation_id"] == 99
    assert payload["point_id"] == 42


def test_calls_back_reservation_service_on_success(endpoint_repo):
    _, _, client = _run(endpoint_repo)
    client.confirm.assert_called_once()
    client.fail.assert_not_called()


def test_confirm_callback_uses_provider_end_time(endpoint_repo):
    _, _, client = _run(endpoint_repo, reserve_return={"reservation_end_time": "2026-06-10T13:00:00+00:00"})
    reservation_id, end_time = client.confirm.call_args[0]
    assert reservation_id == 99
    assert "13:00" in end_time


def test_publishes_failed_on_provider_error(endpoint_repo):
    _, publisher, _ = _run(endpoint_repo, reserve_raises=Exception("provider refused"))
    topic, payload = publisher.publish.call_args[0]
    assert topic == "reservation.failed"
    assert payload["reservation_id"] == 99
    assert "provider refused" in payload["reason"]


def test_calls_fail_callback_on_provider_error(endpoint_repo):
    _, _, client = _run(endpoint_repo, reserve_raises=Exception("timeout"))
    client.fail.assert_called_once()
    client.confirm.assert_not_called()


def test_raises_endpoint_not_found_for_unknown_provider(endpoint_repo):
    publisher = MagicMock()
    client = MagicMock()
    uc = HandleReservationRequestedUseCase(endpoint_repo, publisher, client)
    with pytest.raises(EndpointNotFoundError):
        uc.execute(_event(provider_id=999))


def test_adapter_receives_correct_point_and_duration(endpoint_repo):
    adapter = MagicMock()
    adapter.reserve.return_value = {}
    publisher = MagicMock()
    client = MagicMock()
    uc = HandleReservationRequestedUseCase(endpoint_repo, publisher, client)

    with patch(_PATCH, return_value=adapter):
        uc.execute(_event(point_id=77))

    adapter.reserve.assert_called_once()
    _, kwargs = adapter.reserve.call_args
    assert kwargs["point_id"] == 77
    assert kwargs["minutes"] == 120  # 10:00–12:00 = 120 min


def test_account_id_is_string(endpoint_repo):
    event = _event()
    assert isinstance(event.account_id, str)
    assert event.account_id == "usr_abc123"
