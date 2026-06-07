from __future__ import annotations

import logging
from datetime import datetime, timezone

from app.application.use_cases import HandleReservationRequestedUseCase
from app.domain.events import ReservationRequested
from app.infrastructure.db.repositories import SqlAlchemyEndpointRepository
from app.infrastructure.db.session import get_session
from app.infrastructure.messaging.publisher_factory import get_publisher
from app.infrastructure.reservation_client import HttpReservationClient

logger = logging.getLogger(__name__)

ROUTING_KEY = "reservation.requested"


def parse_reservation_requested(payload: dict) -> ReservationRequested:
    try:
        return ReservationRequested(
            reservation_id=int(payload["reservation_id"]),
            point_id=int(payload["point_id"]),
            provider_id=int(payload["provider_id"]),
            account_id=str(payload["account_id"]),
            reservation_start_time=_parse_dt(str(payload["reservation_start_time"])),
            reservation_end_time=_parse_dt(str(payload["reservation_end_time"])),
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("invalid reservation.requested payload") from exc


def handle_reservation_requested(payload: dict) -> None:
    event = parse_reservation_requested(payload)
    session = get_session()
    try:
        use_case = HandleReservationRequestedUseCase(
            endpoint_repo=SqlAlchemyEndpointRepository(session),
            publisher=get_publisher(),
            reservation_client=HttpReservationClient(),
        )
        use_case.execute(event)
    finally:
        session.close()


def _parse_dt(value: str) -> datetime:
    normalized = value.replace("Z", "+00:00")
    parsed = datetime.fromisoformat(normalized)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)
