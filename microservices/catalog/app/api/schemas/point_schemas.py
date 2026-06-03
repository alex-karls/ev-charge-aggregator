from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.domain.entities import ChargingPoint


class PointResponse(BaseModel):
    """JSON shape for a charging point (GET /points, GET /points/{id})."""

    model_config = ConfigDict(from_attributes=True)

    point_id: int
    provider_id: int
    lon: float
    lat: float
    status: str
    location_name: str = ""
    address: str = ""
    connector_type: str | None = None
    capacity: int | None = None
    kwhprice: float | None = None
    provider_name: str = ""
    last_update: datetime | None = None
    catalog_id: int | None = None
    reserved_until: datetime | None = None

    @classmethod
    def from_entity(cls, point: ChargingPoint) -> PointResponse:
        return cls(
            point_id=point.point_id,
            provider_id=point.provider_id,
            lon=point.lon,
            lat=point.lat,
            status=point.status.value,
            location_name=point.location_name,
            address=point.address,
            connector_type=point.connector_type,
            capacity=point.capacity,
            kwhprice=point.kwhprice,
            provider_name=point.provider_name,
            last_update=point.last_update,
            catalog_id=point.catalog_id,
            reserved_until=point.reserved_until,
        )


class PointListResponse(BaseModel):
    items: list[PointResponse]
    count: int


class HealthResponse(BaseModel):
    status: str = "ok"


class ErrorResponse(BaseModel):
    detail: str
