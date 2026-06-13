from __future__ import annotations

import logging
from datetime import datetime, timezone

from app.application.use_cases import ApplyReservationAddedUseCase
from app.domain.events import ReservationAdded
from app.infrastructure.db.repositories import SqlAlchemyReservationReadModelRepository
from app.infrastructure.db.session import get_session

logger = logging.getLogger(__name__)

ROUTING_KEY = "reservation.added"


def parse_reservation_added_payload(payload: dict) -> ReservationAdded:
    """Map bus JSON (shared contract) to domain event."""
    try:
        reservation_id = int(payload["reservation_id"])
        point_id = int(payload["point_id"])
        provider_id = int(payload["provider_id"])
        start_time = _parse_datetime(str(payload["reservation_start_time"]))
        end_time = _parse_datetime(str(payload["reservation_end_time"]))
        status = str(payload["status"]).strip().lower()
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("invalid reservation.added payload") from exc

    if status not in {"confirmed", "failed"}:
        raise ValueError(f"invalid reservation.added status: {status!r}")

    return ReservationAdded(
        reservation_id=reservation_id,
        point_id=point_id,
        provider_id=provider_id,
        reservation_start_time=start_time,
        reservation_end_time=end_time,
        status=status,
    )


def handle_reservation_added(payload: dict) -> None:
    """Persist final reservation outcome (confirmed or failed) to read model."""
    event = parse_reservation_added_payload(payload)
    session = get_session()
    try:
        repository = SqlAlchemyReservationReadModelRepository(session)
        row = ApplyReservationAddedUseCase(repository).execute(event)
        logger.info(
            "Applied reservation.added reservation_id=%s provider_id=%s status=%s",
            row.reservation_id,
            row.provider_id,
            row.status.value,
        )
    finally:
        session.close()


def _parse_datetime(value: str) -> datetime:
    normalized = value.replace("Z", "+00:00")
    parsed = datetime.fromisoformat(normalized)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)
