from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from ..entities import ReservationReadModel


@dataclass(frozen=True, slots=True)
class ReservationAdded:
    """Inbound payload for reservation.added (reservation → analytics & billing).

    Final outcome only: `status` is `confirmed` or `failed`.
    No account_id on the bus — field set in shared/contracts later.
    """

    reservation_id: int
    point_id: int
    provider_id: str
    reservation_start_time: datetime
    reservation_end_time: datetime
    status: str

    def to_read_model(self) -> ReservationReadModel:
        return ReservationReadModel.from_event(
            reservation_id=self.reservation_id,
            point_id=self.point_id,
            provider_id=self.provider_id,
            reservation_start_time=self.reservation_start_time,
            reservation_end_time=self.reservation_end_time,
            status=self.status,
        )
