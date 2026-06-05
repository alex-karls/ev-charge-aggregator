from __future__ import annotations

from typing import Protocol

from app.domain.entities import Reservation


class GatewayClient(Protocol):
    """Notify API gateway when reservation status changes (for connected clients)."""

    def notify_reservation_confirmed(self, reservation: Reservation) -> None:
        """Hand off confirmed reservation to gateway; must not fail apply use case."""

    def notify_reservation_failed(self, reservation: Reservation) -> None:
        """Hand off failed reservation to gateway; must not fail apply use case."""
