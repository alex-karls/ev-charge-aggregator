from __future__ import annotations

from app.domain.entities import ReservationReadModel


class InMemoryReservationReadModelRepository:
    """In-memory repository for tests and local dev until Step 3 DB adapter."""

    def __init__(self) -> None:
        self._store: dict[int, ReservationReadModel] = {}

    def save(self, reservation: ReservationReadModel) -> ReservationReadModel:
        self._store[reservation.reservation_id] = reservation
        return reservation

    def list_all(self) -> list[ReservationReadModel]:
        return list(self._store.values())

    def list_by_provider_id(self, provider_id: str) -> list[ReservationReadModel]:
        return [
            row
            for row in self._store.values()
            if row.provider_id == provider_id
        ]
