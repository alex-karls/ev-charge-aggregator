from __future__ import annotations

from app.application.ports import ReservationRepository
from app.domain.entities import Reservation
from app.domain.errors import ReservationNotFoundError


class ApplyReservationFailedUseCase:
    """Transition REQUESTED → FAILED (after integration's synchronous answer)."""

    def __init__(self, repository: ReservationRepository) -> None:
        self._repository = repository

    def execute(self, reservation_id: int) -> Reservation:
        reservation = self._repository.get_by_reservation_id(reservation_id)
        if reservation is None:
            raise ReservationNotFoundError(reservation_id)

        reservation.fail()
        return self._repository.save(reservation)
