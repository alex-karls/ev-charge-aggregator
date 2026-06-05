from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class ReservationFailed:
    """Bus payload for reservation.failed (reservation publishes)."""

    reservation_id: int
    point_id: int
    provider_id: int
    account_id: int
    reservation_start_time: datetime
    reservation_end_time: datetime
    status: str = "failed"
    reason: str | None = None

    def to_payload(self) -> dict[str, object]:
        payload: dict[str, object] = {
            "reservation_id": self.reservation_id,
            "point_id": self.point_id,
            "provider_id": self.provider_id,
            "account_id": self.account_id,
            "reservation_start_time": self.reservation_start_time.isoformat(),
            "reservation_end_time": self.reservation_end_time.isoformat(),
            "status": self.status,
        }
        if self.reason is not None:
            payload["reason"] = self.reason
        return payload
