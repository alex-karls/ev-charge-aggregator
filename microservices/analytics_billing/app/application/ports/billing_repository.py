from __future__ import annotations

from typing import Protocol

from app.domain.entities import Billing


class BillingRepository(Protocol):
    """Persistence port for provider invoice rows."""

    def save(self, invoice: Billing) -> Billing:
        """Insert an invoice row and return it with assigned id."""

    def list_all(self) -> list[Billing]:
        """Return every stored invoice row."""

    def list_by_provider_id(self, provider_id: int) -> list[Billing]:
        """Return invoice rows for one provider."""
