from __future__ import annotations

from datetime import datetime
from typing import Protocol

from app.domain.entities import ChargingPoint
from app.domain.enums import PointStatus


class ChargingPointRepository(Protocol):
    """Persistence port for catalog charging points (implemented in infrastructure)."""

    def get_by_point_id(self, point_id: int) -> ChargingPoint | None:
        """Return the point with this business id, or None if it does not exist."""

    def save(self, point: ChargingPoint) -> ChargingPoint:
        """Insert or update a charging point."""

    def search(
        self,
        *,
        status: PointStatus | None = None,
        provider_id: int | None = None,
        lat: float | None = None,
        lon: float | None = None,
        radius_km: float | None = None,
    ) -> list[ChargingPoint]:
        """Return points matching all provided filters (AND)."""

    def list_reserved_expired_before(self, moment: datetime) -> list[ChargingPoint]:
        """Return reserved points whose reserved_until is strictly before moment."""
