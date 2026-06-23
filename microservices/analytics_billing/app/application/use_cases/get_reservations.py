from __future__ import annotations

from dataclasses import dataclass

from app.application.ports import ReservationReadModelRepository
from app.domain.entities import ReservationReadModel
from app.domain.enums import ReservationStatus
from app.domain.value_objects import TimeWindow


@dataclass(frozen=True, slots=True)
class GetReservationsInput:
    """Query reservation read-model rows, optionally filtered by time window.

    period=None returns every stored row (no date filter).
    provider_id=None returns reservations for all providers (operator view).
    status=None returns both confirmed and failed outcomes.
    """

    period: TimeWindow | None = None
    provider_id: str | None = None
    status: ReservationStatus | None = None


class GetReservationsUseCase:
    """List reservations for one provider or all providers."""

    def __init__(self, repository: ReservationReadModelRepository) -> None:
        self._repository = repository

    def execute(self, data: GetReservationsInput) -> list[ReservationReadModel]:
        if data.provider_id is None:
            candidates = self._repository.list_all()
        else:
            candidates = self._repository.list_by_provider_id(data.provider_id)

        return [
            reservation
            for reservation in candidates
            if (data.period is None or data.period.contains(reservation.reservation_start_time))
            and (data.status is None or reservation.status == data.status)
        ]
