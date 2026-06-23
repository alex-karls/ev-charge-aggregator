from __future__ import annotations

from app.application.ports import ReservationRepository
from app.application.reservation_guards import find_active_confirmed_for_account
from app.domain.entities import Reservation
from app.domain.errors import ReservationNotFoundError


class ApplyReservationConfirmedUseCase:
    """Transition REQUESTED → CONFIRMED (after integration's synchronous answer)."""

    def __init__(self, repository: ReservationRepository) -> None:
        self._repository = repository

    def execute(self, reservation_id: int) -> Reservation:
        reservation = self._repository.get_by_reservation_id(reservation_id)
        if reservation is None:
            raise ReservationNotFoundError(reservation_id)

        blocking = find_active_confirmed_for_account(
            self._repository,
            reservation.account_id,
            exclude_reservation_id=reservation.reservation_id,
        )
        if blocking is not None:
            reservation.fail()
            return self._repository.save(reservation)

        reservation.confirm()
        return self._repository.save(reservation)
