from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class ReservationRequested:
    """Inbound payload: reservation service asking integration to reserve a point."""

    reservation_id: int
    point_id: int
    provider_id: str
    account_id: str  # string UUID from accounts service (e.g. usr_...)
    reservation_start_time: datetime
    reservation_end_time: datetime

    @property
    def duration_minutes(self) -> int:
        delta = self.reservation_end_time - self.reservation_start_time
        return max(1, int(delta.total_seconds() / 60))
