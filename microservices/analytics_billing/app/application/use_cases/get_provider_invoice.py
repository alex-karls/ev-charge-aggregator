from __future__ import annotations

from dataclasses import dataclass

from app.application.ports import BillingRepository
from app.domain.entities import Billing
from app.domain.value_objects import TimeWindow


@dataclass(frozen=True, slots=True)
class GetProviderInvoiceInput:
    """Look up one invoice for a provider and exact billing period."""

    provider_id: str
    period: TimeWindow


class GetProviderInvoiceUseCase:
    """Return a single Billing row when start/end match the period exactly."""

    def __init__(self, repository: BillingRepository) -> None:
        self._repository = repository

    def execute(self, data: GetProviderInvoiceInput) -> Billing | None:
        for invoice in self._repository.list_by_provider_id(data.provider_id):
            if _invoice_matches_period(invoice, data.period):
                return invoice
        return None


def _invoice_matches_period(invoice: Billing, period: TimeWindow) -> bool:
    return (
        invoice.start_time == period.from_
        and invoice.end_time == period.to
    )
