from __future__ import annotations

from app.api.schemas import BillingResponse
from app.application.ports import (
    AnalyticsRepository,
    BillingRepository,
    ReservationReadModelRepository,
)
from app.application.use_cases import (
    CreateProviderInvoiceInput,
    CreateProviderInvoiceUseCase,
    GetProviderInvoiceInput,
    GetProviderInvoiceUseCase,
)
from app.domain.value_objects import TimeWindow


def get_or_create_invoice(
    analytics_repository: AnalyticsRepository,
    reservation_repository: ReservationReadModelRepository,
    billing_repository: BillingRepository,
    *,
    provider_id: int,
    period: TimeWindow,
) -> BillingResponse:
    existing = GetProviderInvoiceUseCase(billing_repository).execute(
        GetProviderInvoiceInput(provider_id=provider_id, period=period)
    )
    if existing is not None:
        return BillingResponse.from_entity(existing)

    invoice = CreateProviderInvoiceUseCase(
        analytics_repository,
        reservation_repository,
        billing_repository,
    ).execute(
        CreateProviderInvoiceInput(
            provider_id=provider_id,
            period=period,
        )
    )
    return BillingResponse.from_entity(invoice)
