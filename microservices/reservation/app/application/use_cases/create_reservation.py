from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from app.application.ports import ReservationRepository
from app.domain.entities import Reservation
from app.domain.enums import ReservationStatus
from app.domain.errors import ReservationOverlapError
from app.domain.events import ReservationRequested
from app.domain.value_objects import TimeWindow


@dataclass(frozen=True, slots=True)
class CreateReservationInput:
    """Input for creating a new reservation (e.g. from POST /reservations)."""

    point_id: int
    provider_id: int
    account_id: int
    reservation_start_time: datetime
    reservation_end_time: datetime


@dataclass(frozen=True, slots=True)
class CreateReservationResult:
    """Saved reservation and analytics bus payload (reservation.requested)."""

    reservation: Reservation
    event: ReservationRequested


class CreateReservationUseCase:
    """Create a reservation in REQUESTED state after overlap checks."""

    _BLOCKING_STATUSES = frozenset(
        {ReservationStatus.REQUESTED, ReservationStatus.CONFIRMED}
    )

    def __init__(self, repository: ReservationRepository) -> None:
        self._repository = repository

    def execute(self, data: CreateReservationInput) -> CreateReservationResult:
        window = TimeWindow(
            data.reservation_start_time,
            data.reservation_end_time,
        )
        self._ensure_no_overlap(data.point_id, window)

        reservation = Reservation.create(
            point_id=data.point_id,
            provider_id=data.provider_id,
            account_id=data.account_id,
            reservation_start_time=window.start,
            reservation_end_time=window.end,
        )
        saved = self._repository.save(reservation)
        return CreateReservationResult(
            reservation=saved,
            event=saved.to_requested_event(),
        )

    def _ensure_no_overlap(self, point_id: int, window: TimeWindow) -> None:
        for existing in self._repository.list_by_point_id(point_id):
            if existing.status not in self._BLOCKING_STATUSES:
                continue
            if window.overlaps(existing.time_window):
                raise ReservationOverlapError(
                    point_id,
                    existing.reservation_id,
                )
