from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from ..enums import ReservationStatus
from ..errors import InvalidReservationStatusTransitionError
from ..events import ReservationConfirmed, ReservationFailed, ReservationRequested
from ..value_objects import TimeWindow


@dataclass
class Reservation:
    """Reservation aggregate (v0.1 class diagram / Reservation Data)."""

    point_id: int
    provider_id: int
    account_id: str
    reservation_start_time: datetime
    reservation_end_time: datetime
    reservation_id: int = 0
    status: ReservationStatus = ReservationStatus.REQUESTED

    def __post_init__(self) -> None:
        if self.point_id <= 0:
            raise ValueError("point_id must be positive")
        if self.provider_id <= 0:
            raise ValueError("provider_id must be positive")
        if not self.account_id or not self.account_id.strip():
            raise ValueError("account_id must be a non-empty string")

        window = self.time_window
        self.reservation_start_time = window.start
        self.reservation_end_time = window.end

    @property
    def time_window(self) -> TimeWindow:
        return TimeWindow(self.reservation_start_time, self.reservation_end_time)

    @classmethod
    def create(
        cls,
        *,
        point_id: int,
        provider_id: int,
        account_id: str,
        reservation_start_time: datetime,
        reservation_end_time: datetime,
    ) -> Reservation:
        """New reservation in REQUESTED state (reservation_id assigned on first save)."""
        return cls(
            reservation_id=0,
            point_id=point_id,
            provider_id=provider_id,
            account_id=account_id,
            reservation_start_time=reservation_start_time,
            reservation_end_time=reservation_end_time,
            status=ReservationStatus.REQUESTED,
        )

    def confirm(self) -> None:
        """Mark confirmed after provider/integration success."""
        self._transition_to(ReservationStatus.CONFIRMED, action="confirm")

    def fail(self) -> None:
        """Mark failed when provider/integration rejects the request."""
        self._transition_to(ReservationStatus.FAILED, action="fail")

    def to_requested_event(self) -> ReservationRequested:
        if self.reservation_id <= 0:
            raise ValueError("reservation_id must be assigned before publishing requested event")
        return ReservationRequested(
            reservation_id=self.reservation_id,
            point_id=self.point_id,
            provider_id=self.provider_id,
            account_id=self.account_id,
            reservation_start_time=self.reservation_start_time,
            reservation_end_time=self.reservation_end_time,
        )

    def to_confirmed_event(self) -> ReservationConfirmed:
        if self.reservation_id <= 0:
            raise ValueError("reservation_id must be assigned before publishing confirmed event")
        return ReservationConfirmed(
            reservation_id=self.reservation_id,
            point_id=self.point_id,
            provider_id=self.provider_id,
            account_id=self.account_id,
            reservation_start_time=self.reservation_start_time,
            reservation_end_time=self.reservation_end_time,
        )

    def to_failed_event(self, *, reason: str | None = None) -> ReservationFailed:
        if self.reservation_id <= 0:
            raise ValueError("reservation_id must be assigned before publishing failed event")
        return ReservationFailed(
            reservation_id=self.reservation_id,
            point_id=self.point_id,
            provider_id=self.provider_id,
            account_id=self.account_id,
            reservation_start_time=self.reservation_start_time,
            reservation_end_time=self.reservation_end_time,
            reason=reason,
        )

    def _transition_to(
        self,
        target: ReservationStatus,
        *,
        action: str,
    ) -> None:
        if self.status != ReservationStatus.REQUESTED:
            raise InvalidReservationStatusTransitionError(
                self.reservation_id,
                self.status.value,
                action,
            )
        self.status = target
