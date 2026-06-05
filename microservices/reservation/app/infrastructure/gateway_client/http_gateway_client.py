from __future__ import annotations

import json
import logging
import os
import threading
import urllib.error
import urllib.request

from app.domain.entities import Reservation

logger = logging.getLogger(__name__)

DEFAULT_GATEWAY_BASE_URL = "http://localhost:8000"


class HttpGatewayClient:
    """Fire-and-forget HTTP notifications to API gateway."""

    def __init__(self, base_url: str | None = None) -> None:
        self._base_url = (
            base_url or os.environ.get("GATEWAY_BASE_URL", DEFAULT_GATEWAY_BASE_URL)
        ).rstrip("/")

    def notify_reservation_confirmed(self, reservation: Reservation) -> None:
        self._notify_async(
            f"/internal/reservations/confirmed/{reservation.reservation_id}",
            reservation,
        )

    def notify_reservation_failed(self, reservation: Reservation) -> None:
        self._notify_async(
            f"/internal/reservations/failed/{reservation.reservation_id}",
            reservation,
        )

    def _notify_async(self, path: str, reservation: Reservation) -> None:
        payload = _reservation_payload(reservation)
        thread = threading.Thread(
            target=self._post,
            args=(path, payload),
            daemon=True,
            name=f"gateway-notify-{reservation.reservation_id}",
        )
        thread.start()

    def _post(self, path: str, payload: dict[str, object]) -> None:
        url = f"{self._base_url}{path}"
        body = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                if response.status >= 400:
                    logger.warning(
                        "gateway notify failed: HTTP %s for %s",
                        response.status,
                        url,
                    )
        except urllib.error.HTTPError as exc:
            logger.warning(
                "gateway notify failed: HTTP %s for %s",
                exc.code,
                url,
            )
        except urllib.error.URLError as exc:
            logger.warning("gateway notify failed: unreachable at %s (%s)", url, exc)
        except Exception:
            logger.exception("gateway notify failed for %s", url)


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
