from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class ReservationAdded:
    """Bus payload for reservation.added (final outcome after integration response)."""

    reservation_id: int
    point_id: int
    provider_id: str
    reservation_start_time: datetime
    reservation_end_time: datetime
    status: str

    def to_payload(self) -> dict[str, object]:
        return {
            "reservation_id": self.reservation_id,
            "point_id": self.point_id,
            "provider_id": self.provider_id,
            "reservation_start_time": self.reservation_start_time.isoformat(),
            "reservation_end_time": self.reservation_end_time.isoformat(),
            "status": self.status,
        }
