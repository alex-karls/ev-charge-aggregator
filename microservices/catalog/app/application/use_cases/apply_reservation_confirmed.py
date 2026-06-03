from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from app.application.ports import ChargingPointRepository
from app.domain.entities import ChargingPoint
from app.domain.errors import PointNotFoundError


@dataclass(frozen=True, slots=True)
class ReservationConfirmedInput:
    """Input for reservation.confirmed — catalog updates status and reserved_until."""

    point_id: int
    reservation_end_time: datetime


class ApplyReservationConfirmedUseCase:
    """Mark a charging point as reserved until reservation_end_time."""

    def __init__(self, repository: ChargingPointRepository) -> None:
        self._repository = repository

    def execute(self, event: ReservationConfirmedInput) -> ChargingPoint:
        point = self._repository.get_by_point_id(event.point_id)
        if point is None:
            raise PointNotFoundError(event.point_id)

        end_time = _ensure_utc(event.reservation_end_time)
        point.apply_reservation(end_time)
        return self._repository.save(point)


def _ensure_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)
