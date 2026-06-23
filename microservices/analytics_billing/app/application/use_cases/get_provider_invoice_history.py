from __future__ import annotations

from dataclasses import dataclass

from app.application.ports import BillingRepository
from app.domain.entities import Billing
from app.domain.value_objects import TimeWindow


@dataclass(frozen=True, slots=True)
class GetProviderInvoiceHistoryInput:
    """Query persisted invoice rows (history / reports).

    provider_id=None returns invoices for all providers (operator view).
    period=None returns every stored invoice for the selected provider scope.
    """

    provider_id: str | None = None
    period: TimeWindow | None = None


class GetProviderInvoiceHistoryUseCase:
    """List Billing rows with optional overlap filter on query period."""

    def __init__(self, repository: BillingRepository) -> None:
        self._repository = repository

    def execute(self, data: GetProviderInvoiceHistoryInput) -> list[Billing]:
        if data.provider_id is None:
            candidates = self._repository.list_all()
        else:
            candidates = self._repository.list_by_provider_id(data.provider_id)

        if data.period is None:
            return list(candidates)

        return [
            invoice
            for invoice in candidates
            if _invoice_overlaps_period(invoice, data.period)
        ]


def _invoice_overlaps_period(invoice: Billing, period: TimeWindow) -> bool:
    """True when invoice [start_time, end_time) overlaps period [from_, to)."""
    return invoice.start_time < period.to and invoice.end_time > period.from_
