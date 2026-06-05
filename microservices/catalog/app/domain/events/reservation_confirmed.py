from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class ReservationConfirmed:
    """Inbound payload for reservation.confirmed (reservation → catalog)."""

    point_id: int
    reservation_end_time: datetime
