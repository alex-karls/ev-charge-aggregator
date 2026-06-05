from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.domain.entities import Reservation
from app.domain.enums import ReservationStatus

class ReservationResponse(BaseModel):
    """JSON shape for a reservation (GET /reservation/{reservation_id})."""
    
    model_config = ConfigDict(from_attributes=True)

    reservation_id: int
    point_id: int
    provider_id: int
    account_id: int
    reservation_start_time: datetime
    reservation_end_time: datetime
    status: ReservationStatus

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
    provider_id: int
    account_id: int
    reservation_start_time: datetime
    reservation_end_time: datetime