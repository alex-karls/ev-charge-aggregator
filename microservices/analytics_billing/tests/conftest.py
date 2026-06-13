from datetime import datetime, timedelta, timezone

import pytest

from app.application.mocks import (
    InMemoryAnalyticsRepository,
    InMemoryBillingRepository,
    InMemoryReservationReadModelRepository,
)
from app.application.use_cases import (
    ApplyReservationAddedUseCase,
    CreateProviderInvoiceUseCase,
    GetPointClicksUseCase,
    GetProviderInvoiceHistoryUseCase,
    GetProviderInvoiceUseCase,
    GetReservationsUseCase,
    RecordPointClickUseCase,
)
from app.domain.value_objects import TimeWindow


@pytest.fixture
def analytics_repository() -> InMemoryAnalyticsRepository:
    return InMemoryAnalyticsRepository()


@pytest.fixture
def reservation_repository() -> InMemoryReservationReadModelRepository:
    return InMemoryReservationReadModelRepository()


@pytest.fixture
def billing_repository() -> InMemoryBillingRepository:
    return InMemoryBillingRepository()


@pytest.fixture
def record_click_use_case(
    analytics_repository: InMemoryAnalyticsRepository,
) -> RecordPointClickUseCase:
    return RecordPointClickUseCase(analytics_repository)


@pytest.fixture
def apply_reservation_added_use_case(
    reservation_repository: InMemoryReservationReadModelRepository,
) -> ApplyReservationAddedUseCase:
    return ApplyReservationAddedUseCase(reservation_repository)


@pytest.fixture
def get_clicks_use_case(
    analytics_repository: InMemoryAnalyticsRepository,
) -> GetPointClicksUseCase:
    return GetPointClicksUseCase(analytics_repository)


@pytest.fixture
def get_reservations_use_case(
    reservation_repository: InMemoryReservationReadModelRepository,
) -> GetReservationsUseCase:
    return GetReservationsUseCase(reservation_repository)


@pytest.fixture
def create_invoice_use_case(
    analytics_repository: InMemoryAnalyticsRepository,
    reservation_repository: InMemoryReservationReadModelRepository,
    billing_repository: InMemoryBillingRepository,
) -> CreateProviderInvoiceUseCase:
    return CreateProviderInvoiceUseCase(
        analytics_repository,
        reservation_repository,
        billing_repository,
    )


@pytest.fixture
def get_invoice_use_case(
    billing_repository: InMemoryBillingRepository,
) -> GetProviderInvoiceUseCase:
    return GetProviderInvoiceUseCase(billing_repository)


@pytest.fixture
def get_invoice_history_use_case(
    billing_repository: InMemoryBillingRepository,
) -> GetProviderInvoiceHistoryUseCase:
    return GetProviderInvoiceHistoryUseCase(billing_repository)


def june_window() -> TimeWindow:
    return TimeWindow(
        from_=datetime(2026, 6, 1, 0, 0, tzinfo=timezone.utc),
        to=datetime(2026, 7, 1, 0, 0, tzinfo=timezone.utc),
    )


def june_moment(hour: int = 10) -> datetime:
    return datetime(2026, 6, 15, hour, 0, tzinfo=timezone.utc)


def reservation_times(
    hour: int = 10,
    hours: int = 1,
) -> tuple[datetime, datetime]:
    start = june_moment(hour)
    return start, start + timedelta(hours=hours)
