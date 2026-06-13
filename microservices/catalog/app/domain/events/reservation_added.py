from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ReservationAdded:
    """Inbound payload for reservation.added (reservation → catalog)."""

    point_id: int
    status: str
