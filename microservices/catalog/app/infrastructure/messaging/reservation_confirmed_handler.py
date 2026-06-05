from __future__ import annotations

import logging
from datetime import datetime, timezone

from app.application.use_cases import ApplyReservationConfirmedUseCase
from app.domain.errors import PointNotFoundError
from app.domain.events import ReservationConfirmed
from app.infrastructure.db.repositories import SqlAlchemyChargingPointRepository
from app.infrastructure.db.session import get_session

logger = logging.getLogger(__name__)

ROUTING_KEY = "reservation.confirmed"


def parse_reservation_confirmed_payload(payload: dict) -> ReservationConfirmed:
    """Map full bus JSON (shared contract) to catalog's slim domain event."""
    try:
        point_id = int(payload["point_id"])
        end_time = _parse_datetime(str(payload["reservation_end_time"]))
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("invalid reservation.confirmed payload") from exc

    return ReservationConfirmed(point_id=point_id, reservation_end_time=end_time)


def handle_reservation_confirmed(payload: dict) -> None:
    """Apply reservation.confirmed: mark point reserved until end time."""
    event = parse_reservation_confirmed_payload(payload)
    session = get_session()
    try:
        repository = SqlAlchemyChargingPointRepository(session)
        use_case = ApplyReservationConfirmedUseCase(repository)
        point = use_case.execute(event)
        logger.info(
            "Applied reservation.confirmed for point_id=%s until %s",
            point.point_id,
            point.reserved_until,
        )
    except PointNotFoundError:
        logger.warning(
            "reservation.confirmed for unknown point_id=%s — acking message",
            event.point_id,
        )
        raise
    finally:
        session.close()


def _parse_datetime(value: str) -> datetime:
    normalized = value.replace("Z", "+00:00")
    parsed = datetime.fromisoformat(normalized)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)
