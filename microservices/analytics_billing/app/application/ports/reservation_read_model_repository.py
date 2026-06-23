from __future__ import annotations

from typing import Protocol

from app.domain.entities import ReservationReadModel


class ReservationReadModelRepository(Protocol):
    """Persistence port for reservation read-model rows."""

    def save(self, reservation: ReservationReadModel) -> ReservationReadModel:
        """Insert or replace a read-model row keyed by reservation_id."""

    def list_all(self) -> list[ReservationReadModel]:
        """Return every stored read-model row."""

    def list_by_provider_id(self, provider_id: str) -> list[ReservationReadModel]:
        """Return all read-model rows for a provider (filter by period in use cases)."""
