from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from app.domain.entities import ChargingPoint
from app.domain.enums import PointStatus


class ChargingPointRepository(Protocol):
    """Persistence contract for charging points (implemented by mocks or infrastructure)."""

    def get_by_point_id(self, point_id: int) -> ChargingPoint | None:
        """Return the point with this business id, or None if it does not exist."""

    def save(self, point: ChargingPoint) -> ChargingPoint:
        """Insert or update a charging point."""


@dataclass(frozen=True, slots=True)
class PointSnapshotInput:
    """Input matching points.snapshot.upserted payload (v0.1 draft.md)."""

    point_id: int
    provider_id: int
    lon: float
    lat: float
    status: str | None = None
    location_name: str = ""
    address: str = ""
    connector_type: str | None = None
    capacity: int | None = None
    kwhprice: float | None = None
    provider_name: str = ""
    last_update: datetime | None = None


class UpsertPointSnapshotUseCase:
    """Create or update a charging point from an integration snapshot."""

    def __init__(self, repository: ChargingPointRepository) -> None:
        self._repository = repository

    def execute(self, snapshot: PointSnapshotInput) -> ChargingPoint:
        existing = self._repository.get_by_point_id(snapshot.point_id)
        if existing is None:
            point = _create_from_snapshot(snapshot)
        else:
            existing.update_snapshot(
                provider_id=snapshot.provider_id,
                lon=snapshot.lon,
                lat=snapshot.lat,
                location_name=snapshot.location_name,
                address=snapshot.address,
                connector_type=snapshot.connector_type,
                status=snapshot.status,
                capacity=snapshot.capacity,
                kwhprice=snapshot.kwhprice,
                provider_name=snapshot.provider_name,
                last_update=snapshot.last_update,
            )
            point = existing
        return self._repository.save(point)


def _create_from_snapshot(snapshot: PointSnapshotInput) -> ChargingPoint:
    status = PointStatus.return_status(snapshot.status)
    return ChargingPoint(
        point_id=snapshot.point_id,
        provider_id=snapshot.provider_id,
        lon=snapshot.lon,
        lat=snapshot.lat,
        status=status,
        location_name=snapshot.location_name,
        address=snapshot.address,
        connector_type=snapshot.connector_type,
        capacity=snapshot.capacity,
        kwhprice=snapshot.kwhprice,
        provider_name=snapshot.provider_name,
        last_update=snapshot.last_update,
    )
