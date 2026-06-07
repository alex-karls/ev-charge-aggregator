from __future__ import annotations

import logging

from app.application.ports import (
    EndpointRepository,
    EventPublisher,
    ReservationClient,
)
from app.domain.errors import EndpointNotFoundError
from app.domain.events import ReservationRequested

logger = logging.getLogger(__name__)


class HandleReservationRequestedUseCase:
    """Call the provider to make the reservation; report confirmed or failed."""

    def __init__(
        self,
        endpoint_repo: EndpointRepository,
        publisher: EventPublisher,
        reservation_client: ReservationClient,
    ) -> None:
        self._endpoint_repo = endpoint_repo
        self._publisher = publisher
        self._reservation_client = reservation_client

    def execute(self, event: ReservationRequested) -> None:
        from app.infrastructure.adapters import get_adapter

        endpoint = self._endpoint_repo.get_by_provider_id(event.provider_id)
        if endpoint is None:
            raise EndpointNotFoundError(event.provider_id)

        adapter = get_adapter(endpoint.endpoint_name)

        try:
            result = adapter.reserve(
                endpoint,
                point_id=event.point_id,
                minutes=event.duration_minutes,
            )
            end_time = str(
                result.get("reservation_end_time") or event.reservation_end_time.isoformat()
            )
            self._publisher.publish(
                "reservation.confirmed",
                {
                    "reservation_id": event.reservation_id,
                    "point_id": event.point_id,
                    "reservation_end_time": end_time,
                },
            )
            self._reservation_client.confirm(event.reservation_id, end_time)
            logger.info("reservation_id=%s confirmed by provider_id=%s", event.reservation_id, event.provider_id)

        except Exception as exc:
            reason = str(exc)
            self._publisher.publish(
                "reservation.failed",
                {
                    "reservation_id": event.reservation_id,
                    "point_id": event.point_id,
                    "reason": reason,
                },
            )
            self._reservation_client.fail(event.reservation_id, reason)
            logger.warning(
                "reservation_id=%s failed for provider_id=%s: %s",
                event.reservation_id, event.provider_id, reason,
            )
