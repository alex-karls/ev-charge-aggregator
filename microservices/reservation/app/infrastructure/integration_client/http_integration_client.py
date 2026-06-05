from __future__ import annotations

import json
import logging
import os
import threading
import urllib.error
import urllib.request

from app.domain.entities import Reservation

logger = logging.getLogger(__name__)

DEFAULT_INTEGRATION_BASE_URL = "http://localhost:8004"


class HttpIntegrationClient:
    """Fire-and-forget POST of reservation payload to integration /reservation_requested."""

    def __init__(self, base_url: str | None = None) -> None:
        self._base_url = (
            base_url
            or os.environ.get("INTEGRATION_BASE_URL", DEFAULT_INTEGRATION_BASE_URL)
        ).rstrip("/")

    def notify_reservation_requested(self, reservation: Reservation) -> None:
        """Hand off to integration in a background thread; never raises to caller."""
        payload = _reservation_payload(reservation)
        thread = threading.Thread(
            target=self._post_reservation_requested,
            args=(payload,),
            daemon=True,
            name=f"integration-notify-{reservation.reservation_id}",
        )
        thread.start()

    def _post_reservation_requested(self, payload: dict[str, object]) -> None:
        url = f"{self._base_url}/reservation_requested"
        body = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                if response.status >= 400:
                    logger.warning(
                        "integration notify failed: HTTP %s for %s",
                        response.status,
                        url,
                    )
        except urllib.error.HTTPError as exc:
            logger.warning(
                "integration notify failed: HTTP %s for %s",
                exc.code,
                url,
            )
        except urllib.error.URLError as exc:
            logger.warning("integration notify failed: unreachable at %s (%s)", url, exc)
        except Exception:
            logger.exception("integration notify failed for %s", url)


def _reservation_payload(reservation: Reservation) -> dict[str, object]:
    return {
        "reservation_id": reservation.reservation_id,
        "point_id": reservation.point_id,
        "provider_id": reservation.provider_id,
        "account_id": reservation.account_id,
        "reservation_start_time": reservation.reservation_start_time.isoformat(),
        "reservation_end_time": reservation.reservation_end_time.isoformat(),
        "status": reservation.status.value,
    }
