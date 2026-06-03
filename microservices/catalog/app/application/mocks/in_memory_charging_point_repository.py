from __future__ import annotations

import math
from datetime import datetime

from app.domain.entities import ChargingPoint
from app.domain.enums import PointStatus


class InMemoryChargingPointRepository:
    """In-memory repository for local use and tests until Step 3 DB adapter exists."""

    def __init__(self) -> None:
        self._store: dict[int, ChargingPoint] = {}

    def get_by_point_id(self, point_id: int) -> ChargingPoint | None:
        return self._store.get(point_id)

    def save(self, point: ChargingPoint) -> ChargingPoint:
        self._store[point.point_id] = point
        return point

    def search(
        self,
        *,
        status: PointStatus | None = None,
        provider_id: int | None = None,
        lat: float | None = None,
        lon: float | None = None,
        radius_km: float | None = None,
    ) -> list[ChargingPoint]:
        results = list(self._store.values())

        if status is not None:
            results = [p for p in results if p.status == status]
        if provider_id is not None:
            results = [p for p in results if p.provider_id == provider_id]
        if lat is not None and lon is not None and radius_km is not None:
            results = [
                p
                for p in results
                if _distance_km(lat, lon, p.lat, p.lon) <= radius_km
            ]

        return sorted(results, key=lambda p: p.point_id)

    def list_reserved_expired_before(self, moment: datetime) -> list[ChargingPoint]:
        return sorted(
            [
                p
                for p in self._store.values()
                if p.status == PointStatus.RESERVED
                and p.reserved_until is not None
                and p.reserved_until < moment
            ],
            key=lambda p: p.point_id,
        )


def _distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Haversine distance in kilometres."""
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = (
        math.sin(d_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    )
    return 2 * r * math.asin(math.sqrt(a))
