import pytest

from app.infrastructure.messaging.point_snapshot_upserted_handler import (
    parse_point_snapshot_payload,
)


def test_parse_point_snapshot_maps_contract_payload():
    event = parse_point_snapshot_payload(
        {
            "point_id": 101,
            "provider_id": 1,
            "lon": 23.7275,
            "lat": 37.9838,
            "status": "available",
            "location_name": "Athens Center",
            "address": "Example St 1",
            "connector_type": "CCS",
            "capacity": 50,
            "kwhprice": 0.42,
            "provider_name": "bluePlug",
            "last_update": "2026-06-11T10:00:00Z",
        }
    )

    assert event.point_id == 101
    assert event.provider_id == "1"
    assert event.status == "available"
    assert event.kwhprice == 0.42
    assert event.last_update is not None
    assert event.last_update.tzinfo is not None


def test_parse_point_snapshot_accepts_minimal_required_fields():
    event = parse_point_snapshot_payload(
        {"point_id": 2, "provider_id": 1, "lon": 23.0, "lat": 38.0}
    )

    assert event.status is None
    assert event.provider_id == "1"
    assert event.last_update is None
    assert event.location_name == ""


def test_parse_point_snapshot_rejects_missing_required_fields():
    with pytest.raises(ValueError):
        parse_point_snapshot_payload({"point_id": 1, "provider_id": 1})
