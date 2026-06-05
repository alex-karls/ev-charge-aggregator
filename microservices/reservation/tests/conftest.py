import pytest

from app.application.mocks import InMemoryReservationRepository
from app.application.use_cases import (
    ApplyReservationConfirmedUseCase,
    CreateReservationUseCase,
)


@pytest.fixture
def repository() -> InMemoryReservationRepository:
    return InMemoryReservationRepository()


@pytest.fixture
def create_reservation_use_case(
    repository: InMemoryReservationRepository,
) -> CreateReservationUseCase:
    return CreateReservationUseCase(repository)


@pytest.fixture
def apply_confirmed_use_case(
    repository: InMemoryReservationRepository,
) -> ApplyReservationConfirmedUseCase:
    return ApplyReservationConfirmedUseCase(repository)
