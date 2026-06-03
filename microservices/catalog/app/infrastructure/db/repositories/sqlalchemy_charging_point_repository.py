from __future__ import annotations

import math
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.entities import ChargingPoint
from app.domain.enums import PointStatus
from app.infrastructure.db.write_models import CatalogPointModel


class SqlAlchemyChargingPointRepository:
    """Postgres-backed repository implementing ChargingPointRepository."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_point_id(self, point_id: int) -> ChargingPoint | None:
        row = self._session.scalar(
            select(CatalogPointModel).where(CatalogPointModel.point_id == point_id)
        )
        if row is None:
            return None
        return _to_entity(row)

    def save(self, point: ChargingPoint) -> ChargingPoint:
        row = self._session.scalar(
            select(CatalogPointModel).where(CatalogPointModel.point_id == point.point_id)
        )
        if row is None:
            row = CatalogPointModel()
            self._session.add(row)
        _apply_entity_to_row(point, row)
        self._session.commit()
        self._session.refresh(row)
        return _to_entity(row)

    def search(
        self,
        *,
        status: PointStatus | None = None,
        provider_id: int | None = None,
        lat: float | None = None,
        lon: float | None = None,
        radius_km: float | None = None,
    ) -> list[ChargingPoint]:
        stmt = select(CatalogPointModel)
        if status is not None:
            stmt = stmt.where(CatalogPointModel.status == status.value)
        if provider_id is not None:
            stmt = stmt.where(CatalogPointModel.provider_id == provider_id)

        rows = self._session.scalars(stmt).all()
        points = [_to_entity(row) for row in rows]

        if lat is not None and lon is not None and radius_km is not None:
            points = [
                p for p in points if _distance_km(lat, lon, p.lat, p.lon) <= radius_km
            ]

        return sorted(points, key=lambda p: p.point_id)

    def list_reserved_expired_before(self, moment: datetime) -> list[ChargingPoint]:
        rows = self._session.scalars(
            select(CatalogPointModel).where(
                CatalogPointModel.status == PointStatus.RESERVED.value,
                CatalogPointModel.reserved_until.is_not(None),
                CatalogPointModel.reserved_until < moment,
            )
        ).all()
        return [_to_entity(row) for row in rows]


def _to_entity(row: CatalogPointModel) -> ChargingPoint:
    return ChargingPoint(
        point_id=row.point_id,
        provider_id=row.provider_id,
        lon=row.lon,
        lat=row.lat,
        status=PointStatus.return_status(row.status),
        location_name=row.location_name,
        address=row.address,
        connector_type=row.connector_type,
        capacity=row.capacity,
        kwhprice=row.kwhprice,
        provider_name=row.provider_name,
        last_update=row.last_update,
        catalog_id=row.catalog_id,
        reserved_until=row.reserved_until,
    )


def _apply_entity_to_row(point: ChargingPoint, row: CatalogPointModel) -> None:
    row.point_id = point.point_id
    row.provider_id = point.provider_id
    row.lon = point.lon
    row.lat = point.lat
    row.status = point.status.value
    row.location_name = point.location_name
    row.address = point.address
    row.connector_type = point.connector_type
    row.capacity = point.capacity
    row.kwhprice = point.kwhprice
    row.provider_name = point.provider_name
    row.last_update = point.last_update
    row.reserved_until = point.reserved_until
    if point.catalog_id is not None:
        row.catalog_id = point.catalog_id


def _distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = (
        math.sin(d_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    )
    return 2 * radius * math.asin(math.sqrt(a))
