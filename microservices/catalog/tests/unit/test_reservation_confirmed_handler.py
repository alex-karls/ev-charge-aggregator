from datetime import datetime, timezone

import pytest

from app.infrastructure.messaging.reservation_confirmed_handler import (
    parse_reservation_confirmed_payload,
)


def test_parse_reservation_confirmed_maps_slim_fields_from_full_bus_payload():
    event = parse_reservation_confirmed_payload(
        {
            "reservation_id": 7,
            "point_id": 101,
            "provider_id": 1,
            "account_id": 42,
            "reservation_start_time": "2026-06-15T10:00:00+03:00",
            "reservation_end_time": "2026-06-15T12:00:00+03:00",
            "status": "confirmed",
        }
    )

    assert event.point_id == 101
    assert event.reservation_end_time == datetime.fromisoformat(
        "2026-06-15T12:00:00+03:00"
    ).astimezone(timezone.utc)


def test_parse_reservation_confirmed_rejects_missing_fields():
    with pytest.raises(ValueError):
        parse_reservation_confirmed_payload({"point_id": 1})
