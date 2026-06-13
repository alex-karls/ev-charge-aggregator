from __future__ import annotations

from app.application.ports import ChargingPointRepository
from app.domain.entities import ChargingPoint
from app.domain.errors import PointNotFoundError
from app.domain.events import ReservationAdded


class ApplyReservationAddedUseCase:
    """Apply reservation.added: mark reserved on confirmed, no-op on failed."""

    def __init__(self, repository: ChargingPointRepository) -> None:
        self._repository = repository

    def execute(self, event: ReservationAdded) -> ChargingPoint | None:
        if event.status != "confirmed":
            return None

        point = self._repository.get_by_point_id(event.point_id)
        if point is None:
            raise PointNotFoundError(event.point_id)

        point.apply_reservation()
        return self._repository.save(point)
