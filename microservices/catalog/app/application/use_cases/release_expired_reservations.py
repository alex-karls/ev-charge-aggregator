from __future__ import annotations

from datetime import datetime, timezone

from app.application.ports import ChargingPointRepository
from app.domain.entities import ChargingPoint


class ReleaseExpiredReservationsUseCase:
    """Set reserved points back to available when reserved_until has passed."""

    def __init__(self, repository: ChargingPointRepository) -> None:
        self._repository = repository

    def execute(self, *, now: datetime | None = None) -> list[ChargingPoint]:
        moment = _ensure_utc(now or datetime.now(timezone.utc))
        expired = self._repository.list_reserved_expired_before(moment)
        released: list[ChargingPoint] = []
        for point in expired:
            point.release_reservation()
            released.append(self._repository.save(point))
        return released


def _ensure_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)
