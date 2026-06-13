from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from ..enums import ReservationStatus


@dataclass(frozen=True)
class ReservationReadModel:
    """Read-only copy of a final reservation outcome from the bus.

    End-user account_id is not stored here — analytics bills providers, not consumers.
    """

    reservation_id: int
    point_id: int
    provider_id: int
    reservation_start_time: datetime
    reservation_end_time: datetime
    status: ReservationStatus

    def __post_init__(self) -> None:
        if self.reservation_id <= 0:
            raise ValueError("reservation_id must be positive")
        if self.point_id <= 0:
            raise ValueError("point_id must be positive")
        if self.provider_id <= 0:
            raise ValueError("provider_id must be positive")
        if self.reservation_end_time <= self.reservation_start_time:
            raise ValueError("reservation_end_time must be after reservation_start_time")

    @classmethod
    def from_event(
        cls,
        *,
        reservation_id: int,
        point_id: int,
        provider_id: int,
        reservation_start_time: datetime,
        reservation_end_time: datetime,
        status: ReservationStatus | str,
    ) -> ReservationReadModel:
        """Build a snapshot from a reservation bus payload (insert only)."""
        resolved = (
            ReservationStatus.return_status(status)
            if isinstance(status, str)
            else status
        )
        return cls(
            reservation_id=reservation_id,
            point_id=point_id,
            provider_id=provider_id,
            reservation_start_time=reservation_start_time,
            reservation_end_time=reservation_end_time,
            status=resolved,
        )

    @property
    def is_confirmed(self) -> bool:
        return self.status == ReservationStatus.CONFIRMED

    @property
    def is_failed(self) -> bool:
        return self.status == ReservationStatus.FAILED
