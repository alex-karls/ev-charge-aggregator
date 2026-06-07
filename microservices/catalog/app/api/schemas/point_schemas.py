from __future__ import annotations

import os
from datetime import datetime
from functools import lru_cache
from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict, field_serializer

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

    @field_serializer("last_update", "reserved_until")
    def serialize_datetime(self, value: datetime | None) -> str | None:
        if value is None:
            return None
        return _to_local(value).isoformat()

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


def _to_local(value: datetime) -> datetime:
    if value.tzinfo is None:
        value = value.replace(tzinfo=ZoneInfo("UTC"))
    return value.astimezone(_local_timezone())


@lru_cache(maxsize=1)
def _local_timezone() -> ZoneInfo:
    return ZoneInfo(os.getenv("TZ", "Europe/Athens"))
