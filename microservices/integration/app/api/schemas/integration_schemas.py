from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str = "ok"


class PointResponse(BaseModel):
    point_id: int | None = None
    provider_id: str
    lon: float | None = None
    lat: float | None = None
    status: str = ""
    location_name: str = ""
    address: str = ""
    connector_type: str | None = None
    capacity: int | None = None
    kwhprice: float | None = None
    provider_name: str = ""
    last_update: datetime | None = None

    @classmethod
    def from_dict(cls, data: dict) -> PointResponse:
        return cls(**{k: v for k, v in data.items() if k in cls.model_fields})


class PointListResponse(BaseModel):
    items: list[PointResponse]
    count: int


class ReservationRequestBody(BaseModel):
    reservation_id: int
    point_id: int
    provider_id: str
    account_id: str
    reservation_start_time: datetime
    reservation_end_time: datetime


class ReservationResultResponse(BaseModel):
    reservation_id: int
    status: str
    message: str = ""


class EndpointCacheResponse(BaseModel):
    endpoint_id: int
    endpoint_name: str
    last_attempt: datetime
    last_successful_sync: datetime | None = None
    response_code: int | None = None
    message: str = ""


class RegisterEndpointResponse(BaseModel):
    endpoint_id: int
    provider_id: str
    endpoint_name: str
    api_base_url: str


class EndpointListResponse(BaseModel):
    items: list[RegisterEndpointResponse]
    count: int
