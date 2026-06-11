from __future__ import annotations

from typing import Protocol

from app.domain.entities import Reservation


class IntegrationClient(Protocol):
    """Outbound client: reservation → integration, synchronous request/response."""

    def request_reservation(self, reservation: Reservation) -> bool:
        """Forward the reservation to integration and wait for the outcome.

        Returns True when the provider confirmed, False when it failed.
        Transport errors are treated as failure (must not raise to caller).
        """
        ...
