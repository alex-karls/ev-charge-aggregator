from datetime import datetime, timezone

import pytest

from app.infrastructure.messaging.reservation_added_handler import (
    parse_reservation_added_payload,
)


def test_parse_reservation_added_maps_contract_payload():
    event = parse_reservation_added_payload(
        {
            "reservation_id": 7,
            "point_id": 101,
            "provider_id": 2,
            "reservation_start_time": "2026-06-15T10:00:00+03:00",
            "reservation_end_time": "2026-06-15T12:00:00+03:00",
            "status": "confirmed",
        }
    )

    assert event.reservation_id == 7
    assert event.point_id == 101
    assert event.provider_id == "2"
    assert event.status == "confirmed"
    assert event.reservation_start_time == datetime.fromisoformat(
        "2026-06-15T10:00:00+03:00"
    ).astimezone(timezone.utc)
    assert event.reservation_end_time == datetime.fromisoformat(
        "2026-06-15T12:00:00+03:00"
    ).astimezone(timezone.utc)


def test_parse_reservation_added_accepts_failed_status():
    event = parse_reservation_added_payload(
        {
            "reservation_id": 8,
            "point_id": 101,
            "provider_id": 2,
            "reservation_start_time": "2026-06-15T10:00:00+03:00",
            "reservation_end_time": "2026-06-15T12:00:00+03:00",
            "status": "failed",
        }
    )

    assert event.status == "failed"


def test_parse_reservation_added_rejects_missing_fields():
    with pytest.raises(ValueError):
        parse_reservation_added_payload({"reservation_id": 1})


def test_parse_reservation_added_rejects_unknown_status():
    with pytest.raises(ValueError):
        parse_reservation_added_payload(
            {
                "reservation_id": 1,
                "point_id": 10,
                "provider_id": 2,
                "reservation_start_time": "2026-06-15T10:00:00+03:00",
                "reservation_end_time": "2026-06-15T12:00:00+03:00",
                "status": "requested",
            }
        )
