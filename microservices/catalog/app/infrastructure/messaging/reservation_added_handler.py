from __future__ import annotations

import logging

from app.application.use_cases import ApplyReservationAddedUseCase
from app.domain.errors import PointNotFoundError
from app.domain.events import ReservationAdded
from app.infrastructure.db.repositories import SqlAlchemyChargingPointRepository
from app.infrastructure.db.session import get_session

logger = logging.getLogger(__name__)

ROUTING_KEY = "reservation.added"


def parse_reservation_added_payload(payload: dict) -> ReservationAdded:
    """Map bus JSON (shared contract) to catalog's domain event."""
    try:
        point_id = int(payload["point_id"])
        status = str(payload["status"]).strip().lower()
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("invalid reservation.added payload") from exc

    if status not in {"confirmed", "failed"}:
        raise ValueError(f"invalid reservation.added status: {status!r}")

    return ReservationAdded(point_id=point_id, status=status)


def handle_reservation_added(payload: dict) -> None:
    """Apply reservation.added when confirmed; ignore failed outcomes."""
    event = parse_reservation_added_payload(payload)
    if event.status == "failed":
        logger.info(
            "reservation.added status=failed for point_id=%s — no catalog change",
            event.point_id,
        )
        return

    session = get_session()
    try:
        repository = SqlAlchemyChargingPointRepository(session)
        use_case = ApplyReservationAddedUseCase(repository)
        point = use_case.execute(event)
        if point is not None:
            logger.info(
                "Applied reservation.added for point_id=%s (status=reserved)",
                point.point_id,
            )
    except PointNotFoundError:
        logger.warning(
            "reservation.added for unknown point_id=%s — acking message",
            event.point_id,
        )
        raise
    finally:
        session.close()
