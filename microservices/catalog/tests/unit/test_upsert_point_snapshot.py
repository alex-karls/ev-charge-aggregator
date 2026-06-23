from app.application.use_cases import UpsertPointSnapshotUseCase
from app.domain.events import PointSnapshotUpserted
from app.domain.enums import PointStatus


def test_upsert_creates_point(upsert_use_case: UpsertPointSnapshotUseCase, sample_snapshot):
    point = upsert_use_case.execute(sample_snapshot)

    assert point.point_id == 1
    assert point.status == PointStatus.AVAILABLE
    assert point.location_name == "Athens"
    assert point.kwhprice == 0.42


def test_upsert_updates_existing_point(upsert_use_case: UpsertPointSnapshotUseCase, sample_snapshot):
    upsert_use_case.execute(sample_snapshot)

    updated = upsert_use_case.execute(
        PointSnapshotUpserted(
            point_id=1,
            provider_id="10",
            lon=23.7275,
            lat=37.9838,
            status="charging",
            location_name="Athens Center",
        )
    )

    assert updated.status == PointStatus.CHARGING
    assert updated.location_name == "Athens Center"


def test_upsert_unknown_provider_status_becomes_unknown(upsert_use_case: UpsertPointSnapshotUseCase):
    point = upsert_use_case.execute(
        PointSnapshotUpserted(
            point_id=2,
            provider_id="10",
            lon=23.0,
            lat=38.0,
            status="provider-custom-code",
        )
    )

    assert point.status == PointStatus.UNKNOWN
