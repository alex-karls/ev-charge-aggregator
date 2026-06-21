from __future__ import annotations

import logging

from app.application.ports import EndpointRepository
from app.domain.errors import EndpointNotFoundError
from app.domain.events import ReservationRequested

logger = logging.getLogger(__name__)


class HandleReservationRequestedUseCase:
    """Call the provider to make the reservation; report confirmed or failed."""

    def __init__(
        self,
        endpoint_repo: EndpointRepository,
    ) -> None:
        self._endpoint_repo = endpoint_repo

    def execute(self, event: ReservationRequested) -> bool:
        """Return True if the provider confirmed the reservation, False otherwise."""
        from app.infrastructure.adapters import get_adapter

        endpoint = self._endpoint_repo.get_by_provider_id(event.provider_id)
        if endpoint is None:
            logger.warning("no endpoint for provider_id=%s", event.provider_id)
            return False

        adapter = get_adapter(endpoint.endpoint_name)

        try:
            result = adapter.reserve(
                endpoint,
                point_id=event.point_id,
                minutes=event.duration_minutes,
            )
            logger.info("reservation_id=%s confirmed by provider_id=%s result=%s", event.reservation_id, event.provider_id, result)
            return True

        except Exception as exc:
            logger.warning(
                "reservation_id=%s failed for provider_id=%s: %s",
                event.reservation_id, event.provider_id, exc,
            )
            return False
