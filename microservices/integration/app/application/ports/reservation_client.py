from __future__ import annotations

from typing import Protocol


class ReservationClient(Protocol):
    def confirm(self, reservation_id: int, reservation_end_time: str) -> None: ...
    def fail(self, reservation_id: int, reason: str) -> None: ...
