from app.application.use_cases import PointSearchParams, UpsertPointSnapshotUseCase
from app.domain.events import PointSnapshotUpserted
from app.domain.enums import PointStatus


def _seed_points(upsert: UpsertPointSnapshotUseCase) -> None:
    upsert.execute(
        PointSnapshotUpserted(1, "10", 23.7, 37.9, status="available")
    )
    upsert.execute(
        PointSnapshotUpserted(2, "10", 23.8, 37.95, status="charging")
    )
    upsert.execute(
        PointSnapshotUpserted(3, "20", 25.0, 40.0, status="available")
    )


def test_search_filters_by_status(
    upsert_use_case: UpsertPointSnapshotUseCase,
    search_use_case,
):
    _seed_points(upsert_use_case)

    results = search_use_case.execute(PointSearchParams(status="available"))

    assert len(results) == 2
    assert {p.point_id for p in results} == {1, 3}
    assert all(p.status == PointStatus.AVAILABLE for p in results)


def test_search_filters_by_provider_id(
    upsert_use_case: UpsertPointSnapshotUseCase,
    search_use_case,
):
    _seed_points(upsert_use_case)

    results = search_use_case.execute(PointSearchParams(provider_id="10"))

    assert len(results) == 2
    assert {p.point_id for p in results} == {1, 2}


def test_search_filters_by_radius_km(
    upsert_use_case: UpsertPointSnapshotUseCase,
    search_use_case,
):
    _seed_points(upsert_use_case)

    results = search_use_case.execute(
        PointSearchParams(lat=37.9, lon=23.7, radius_km=15)
    )

    assert len(results) == 2
    assert {p.point_id for p in results} == {1, 2}
