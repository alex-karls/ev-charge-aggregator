from __future__ import annotations

from dataclasses import dataclass

from app.application.ports import (
    AnalyticsRepository,
    BillingRepository,
    ReservationReadModelRepository,
)
from app.domain.entities import Billing
from app.domain.services import PricingEngine, UsageAggregator
from app.domain.value_objects import TimeWindow


@dataclass(frozen=True, slots=True)
class CreateProviderInvoiceInput:
    """Snapshot provider usage in a period and persist one invoice row."""

    provider_id: str
    period: TimeWindow


class CreateProviderInvoiceUseCase:
    """Aggregate usage, price it, and store a Billing row for one provider."""

    def __init__(
        self,
        analytics_repository: AnalyticsRepository,
        reservation_repository: ReservationReadModelRepository,
        billing_repository: BillingRepository,
        *,
        pricing_engine: PricingEngine | None = None,
        usage_aggregator: UsageAggregator | None = None,
    ) -> None:
        self._analytics_repository = analytics_repository
        self._reservation_repository = reservation_repository
        self._billing_repository = billing_repository
        self._pricing_engine = pricing_engine or PricingEngine()
        self._usage_aggregator = usage_aggregator or UsageAggregator()

    def execute(self, data: CreateProviderInvoiceInput) -> Billing:
        clicks = self._analytics_repository.list_by_provider_id(data.provider_id)
        reservations = self._reservation_repository.list_by_provider_id(
            data.provider_id
        )

        totals = self._usage_aggregator.aggregate(
            provider_id=data.provider_id,
            period=data.period,
            clicks=clicks,
            reservations=reservations,
        )

        invoice = self._pricing_engine.create_billing(
            provider_id=data.provider_id,
            period=data.period,
            totals=totals,
        )
        return self._billing_repository.save(invoice)
