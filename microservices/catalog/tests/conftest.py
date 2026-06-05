import pytest

from app.application.mocks import InMemoryChargingPointRepository
from app.application.use_cases import (
    ApplyReservationConfirmedUseCase,
    GetPointByIdUseCase,
    ReleaseExpiredReservationsUseCase,
    SearchPointsUseCase,
    UpsertPointSnapshotUseCase,
)
from app.domain.events import PointSnapshotUpserted


@pytest.fixture
def repository() -> InMemoryChargingPointRepository:
    return InMemoryChargingPointRepository()


@pytest.fixture
def upsert_use_case(repository: InMemoryChargingPointRepository) -> UpsertPointSnapshotUseCase:
    return UpsertPointSnapshotUseCase(repository)


@pytest.fixture
def search_use_case(repository: InMemoryChargingPointRepository) -> SearchPointsUseCase:
    return SearchPointsUseCase(repository)


@pytest.fixture
def get_by_id_use_case(repository: InMemoryChargingPointRepository) -> GetPointByIdUseCase:
    return GetPointByIdUseCase(repository)


@pytest.fixture
def reservation_confirmed_use_case(
    repository: InMemoryChargingPointRepository,
) -> ApplyReservationConfirmedUseCase:
    return ApplyReservationConfirmedUseCase(repository)


@pytest.fixture
def release_expired_use_case(
    repository: InMemoryChargingPointRepository,
) -> ReleaseExpiredReservationsUseCase:
    return ReleaseExpiredReservationsUseCase(repository)


@pytest.fixture
def sample_snapshot() -> PointSnapshotUpserted:
    return PointSnapshotUpserted(
        point_id=1,
        provider_id=10,
        lon=23.7275,
        lat=37.9838,
        location_name="Athens",
        status="available",
        kwhprice=0.42,
    )
