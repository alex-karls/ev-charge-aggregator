from datetime import datetime

from pydantic import BaseModel, Field


class ReservationRequest(BaseModel):
    point_id: int = Field(gt=0)
    provider_id: int = Field(gt=0)
    account_id: str = Field(
        min_length=1,
        description=(
            "Temporary compatibility field. Reservation service is expected to "
            "migrate this to the universal Accounts user_id."
        ),
    )
    reservation_start_time: datetime
    reservation_end_time: datetime


class RecordClickRequest(BaseModel):
    point_id: int = Field(gt=0)
    provider_id: int = Field(gt=0)
