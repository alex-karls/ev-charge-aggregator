from __future__ import annotations

from app.domain.entities import Reservation


class InMemoryReservationRepository:
    """In-memory repository for tests and local dev until Step 3 DB adapter."""

    def __init__(self) -> None:
        self._store: dict[int, Reservation] = {}

    def get_by_reservation_id(self, reservation_id: int) -> Reservation | None:
        return self._store.get(reservation_id)

    def save(self, reservation: Reservation) -> Reservation:
        if reservation.reservation_id <= 0:
            reservation.reservation_id = self._next_id()
        self._store[reservation.reservation_id] = reservation
        return reservation

    def list_by_point_id(self, point_id: int) -> list[Reservation]:
        return [r for r in self._store.values() if r.point_id == point_id]

    def list_by_account_id(self, account_id: str) -> list[Reservation]:
        return [r for r in self._store.values() if r.account_id == account_id]

    def _next_id(self) -> int:
        if not self._store:
            return 1
        return max(self._store.keys()) + 1
