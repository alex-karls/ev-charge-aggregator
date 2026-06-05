from __future__ import annotations

from typing import Protocol

from app.domain.entities import Reservation


class IntegrationClient(Protocol):
    """Outbound client: reservation → integration after create (fire-and-forget)."""

    def notify_reservation_requested(self, reservation: Reservation) -> None:
        """Hand off full reservation to integration; must not block or fail create."""
