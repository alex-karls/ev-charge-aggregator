from __future__ import annotations

import json
import logging
import os
import urllib.error
import urllib.request

from app.domain.entities import Reservation

logger = logging.getLogger(__name__)

DEFAULT_INTEGRATION_BASE_URL = "http://localhost:8004"
DEFAULT_TIMEOUT_SECONDS = 30.0


class HttpIntegrationClient:
    """Synchronous POST of reservation payload to integration /reservation_requested.

    The integration response body decides the outcome:
    {"status": "confirmed"} or {"status": "failed"}.
    Any transport error, timeout, or unexpected body counts as failed.
    """

    def __init__(self, base_url: str | None = None, timeout: float | None = None) -> None:
        self._base_url = (
            base_url
            or os.environ.get("INTEGRATION_BASE_URL", DEFAULT_INTEGRATION_BASE_URL)
        ).rstrip("/")
        self._timeout = timeout or float(
            os.environ.get("INTEGRATION_TIMEOUT_SECONDS", str(DEFAULT_TIMEOUT_SECONDS))
        )

    def request_reservation(self, reservation: Reservation) -> bool:
        url = f"{self._base_url}/reservation_requested"
        body = json.dumps(_reservation_payload(reservation)).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self._timeout) as response:
                return _parse_outcome(response.read(), url)
        except urllib.error.HTTPError as exc:
            logger.warning(
                "integration request failed: HTTP %s for %s — treating as failed",
                exc.code,
                url,
            )
        except urllib.error.URLError as exc:
            logger.warning(
                "integration unreachable at %s (%s) — treating as failed", url, exc
            )
        except Exception:
            logger.exception("integration request failed for %s — treating as failed", url)
        return False


def _parse_outcome(raw_body: bytes, url: str) -> bool:
    try:
        payload = json.loads(raw_body.decode("utf-8"))
        status = str(payload["status"]).strip().lower()
    except (ValueError, KeyError, TypeError):
        logger.warning(
            "integration returned unexpected body from %s — treating as failed", url
        )
        return False

    if status == "confirmed":
        return True
    if status != "failed":
        logger.warning(
            "integration returned unknown status %r from %s — treating as failed",
            status,
            url,
        )
    return False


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
