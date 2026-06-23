from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from app.application.reservation_guards import find_active_confirmed_for_account
from app.application.ports import ReservationRepository
from app.domain.entities import Reservation
from app.domain.enums import ReservationStatus
from app.domain.errors import ActiveUserReservationError, ReservationOverlapError
from app.domain.value_objects import TimeWindow


@dataclass(frozen=True, slots=True)
class CreateReservationInput:
    """Input for creating a new reservation (e.g. from POST /reservations)."""

    point_id: int
    provider_id: str
    account_id: str
    reservation_start_time: datetime
    reservation_end_time: datetime


class CreateReservationUseCase:
    """Create a reservation in REQUESTED state after conflict checks.

    Two independent rules apply:
    - per account: at most one confirmed reservation that has not ended yet
    - per point: no overlapping requested/confirmed windows (other users)
    """

    _BLOCKING_STATUSES = frozenset(
        {ReservationStatus.REQUESTED, ReservationStatus.CONFIRMED}
    )

    def __init__(self, repository: ReservationRepository) -> None:
        self._repository = repository

    def execute(self, data: CreateReservationInput) -> Reservation:
        window = TimeWindow(
            data.reservation_start_time,
            data.reservation_end_time,
        )
        self._ensure_no_active_user_reservation(data.account_id)
        self._ensure_no_overlap(data.point_id, window)

        reservation = Reservation.create(
            point_id=data.point_id,
            provider_id=data.provider_id,
            account_id=data.account_id,
            reservation_start_time=window.start,
            reservation_end_time=window.end,
        )
        return self._repository.save(reservation)

    def _ensure_no_active_user_reservation(self, account_id: str) -> None:
        active = find_active_confirmed_for_account(self._repository, account_id)
        if active is not None:
            raise ActiveUserReservationError(account_id, active.reservation_id)

    def _ensure_no_overlap(self, point_id: int, window: TimeWindow) -> None:
        for existing in self._repository.list_by_point_id(point_id):
            if existing.status not in self._BLOCKING_STATUSES:
                continue
            if window.overlaps(existing.time_window):
                raise ReservationOverlapError(
                    point_id,
                    existing.reservation_id,
                )
