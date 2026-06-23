from __future__ import annotations

import os
from datetime import datetime
from functools import lru_cache
from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict, field_serializer

from app.domain.entities import Reservation
from app.domain.enums import ReservationStatus

class ReservationResponse(BaseModel):
    """JSON shape for a reservation (GET /reservation/{reservation_id})."""
    
    model_config = ConfigDict(from_attributes=True)

    reservation_id: int
    point_id: int
    provider_id: str
    account_id: str
    reservation_start_time: datetime
    reservation_end_time: datetime
    status: ReservationStatus

    @field_serializer("reservation_start_time", "reservation_end_time")
    def serialize_datetime(self, value: datetime) -> str:
        return _to_local(value).isoformat()

    @classmethod
    def from_entity(cls, reservation: Reservation) -> ReservationResponse:
        return cls(
            reservation_id = reservation.reservation_id,
            point_id = reservation.point_id,
            provider_id = reservation.provider_id,
            account_id = reservation.account_id,
            reservation_start_time = reservation.reservation_start_time,
            reservation_end_time = reservation.reservation_end_time,
            status = reservation.status
        )

class HealthResponse(BaseModel):
    status: str = "ok"


class ErrorResponse(BaseModel):
    detail: str

class CreateReservationRequest(BaseModel):
    point_id: int
    provider_id: str
    account_id: str
    reservation_start_time: datetime
    reservation_end_time: datetime


def _to_local(value: datetime) -> datetime:
    if value.tzinfo is None:
        value = value.replace(tzinfo=ZoneInfo("UTC"))
    return value.astimezone(_local_timezone())


@lru_cache(maxsize=1)
def _local_timezone() -> ZoneInfo:
    return ZoneInfo(os.getenv("TZ", "Europe/Athens"))
