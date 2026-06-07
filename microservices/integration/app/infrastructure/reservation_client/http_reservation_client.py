from __future__ import annotations

import logging
import os

import httpx

logger = logging.getLogger(__name__)

DEFAULT_RESERVATION_BASE_URL = "http://localhost:8003"
_TIMEOUT = 15.0


class HttpReservationClient:
    """Synchronous HTTP callbacks to the reservation service.

    Called after a provider confirms or rejects a reservation.
    Synchronous (not fire-and-forget) so failures surface immediately.
    """

    def __init__(self, base_url: str | None = None) -> None:
        self._base_url = (
            base_url or os.environ.get("RESERVATION_BASE_URL", DEFAULT_RESERVATION_BASE_URL)
        ).rstrip("/")

    def confirm(self, reservation_id: int, reservation_end_time: str) -> None:
        url = f"{self._base_url}/reservations/confirmed/{reservation_id}"
        try:
            response = httpx.post(url, timeout=_TIMEOUT)
            response.raise_for_status()
            logger.info("reservation_id=%s confirmed via callback", reservation_id)
        except httpx.HTTPStatusError as exc:
            logger.warning(
                "confirm callback failed HTTP %s for reservation_id=%s",
                exc.response.status_code,
                reservation_id,
            )
        except httpx.RequestError as exc:
            logger.warning("confirm callback unreachable for reservation_id=%s: %s", reservation_id, exc)

    def fail(self, reservation_id: int, reason: str) -> None:
        url = f"{self._base_url}/reservations/failed/{reservation_id}"
        try:
            response = httpx.post(url, timeout=_TIMEOUT)
            response.raise_for_status()
            logger.info("reservation_id=%s marked failed via callback", reservation_id)
        except httpx.HTTPStatusError as exc:
            logger.warning(
                "fail callback HTTP %s for reservation_id=%s",
                exc.response.status_code,
                reservation_id,
            )
        except httpx.RequestError as exc:
            logger.warning("fail callback unreachable for reservation_id=%s: %s", reservation_id, exc)
