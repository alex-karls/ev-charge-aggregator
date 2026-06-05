from __future__ import annotations

from app.application.ports import ChargingPointRepository
from app.domain.entities import ChargingPoint
from app.domain.enums import PointStatus
from app.domain.events import PointSnapshotUpserted


class UpsertPointSnapshotUseCase:
    """Create or update a charging point from an integration snapshot."""

    def __init__(self, repository: ChargingPointRepository) -> None:
        self._repository = repository

    def execute(self, event: PointSnapshotUpserted) -> ChargingPoint:
        existing = self._repository.get_by_point_id(event.point_id)
        if existing is None:
            point = _create_from_snapshot(event)
        else:
            existing.update_snapshot(
                provider_id=event.provider_id,
                lon=event.lon,
                lat=event.lat,
                location_name=event.location_name,
                address=event.address,
                connector_type=event.connector_type,
                status=event.status,
                capacity=event.capacity,
                kwhprice=event.kwhprice,
                provider_name=event.provider_name,
                last_update=event.last_update,
            )
            point = existing
        return self._repository.save(point)


def _create_from_snapshot(event: PointSnapshotUpserted) -> ChargingPoint:
    status = PointStatus.return_status(event.status)
    return ChargingPoint(
        point_id=event.point_id,
        provider_id=event.provider_id,
        lon=event.lon,
        lat=event.lat,
        status=status,
        location_name=event.location_name,
        address=event.address,
        connector_type=event.connector_type,
        capacity=event.capacity,
        kwhprice=event.kwhprice,
        provider_name=event.provider_name,
        last_update=event.last_update,
    )
