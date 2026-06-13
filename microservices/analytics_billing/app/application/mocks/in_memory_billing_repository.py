from __future__ import annotations

from app.domain.entities import Billing


class InMemoryBillingRepository:
    """In-memory repository for tests and local dev until Step 3 DB adapter."""

    def __init__(self) -> None:
        self._store: dict[int, Billing] = {}

    def save(self, invoice: Billing) -> Billing:
        if invoice.invoice_id <= 0:
            invoice.invoice_id = self._next_id()
        self._store[invoice.invoice_id] = invoice
        return invoice

    def list_all(self) -> list[Billing]:
        return list(self._store.values())

    def list_by_provider_id(self, provider_id: int) -> list[Billing]:
        return [
            invoice
            for invoice in self._store.values()
            if invoice.provider_id == provider_id
        ]

    def _next_id(self) -> int:
        if not self._store:
            return 1
        return max(self._store.keys()) + 1
