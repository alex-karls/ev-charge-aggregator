from __future__ import annotations

from typing import Protocol

from app.domain.entities import Reservation


class ReservationRepository(Protocol):
    """Persistence port for reservations (implemented in mocks or infrastructure)."""

    def get_by_reservation_id(self, reservation_id: int) -> Reservation | None:
        """Return the reservation with this id, or None if it does not exist."""

    def save(self, reservation: Reservation) -> Reservation:
        """Insert or update a reservation."""

    def list_by_point_id(self, point_id: int) -> list[Reservation]:
        """Return all reservations for a charging point (any status)."""

    def list_by_account_id(self, account_id: str) -> list[Reservation]:
        """Return all reservations for a user account (any status)."""
