from __future__ import annotations

import logging
from collections.abc import Callable

from app.domain.errors import PointNotFoundError
from app.infrastructure.messaging.point_snapshot_upserted_handler import (
    ROUTING_KEY as POINT_SNAPSHOT_UPSERTED_KEY,
    handle_point_snapshot_upserted,
)
from app.infrastructure.messaging.reservation_confirmed_handler import (
    ROUTING_KEY as RESERVATION_CONFIRMED_KEY,
    handle_reservation_confirmed,
)

logger = logging.getLogger(__name__)

MessageHandler = Callable[[dict], None]


def dispatch_event(routing_key: str, payload: dict) -> None:
    """Route broker messages to catalog handlers by routing key."""
    handlers: dict[str, MessageHandler] = {
        RESERVATION_CONFIRMED_KEY: handle_reservation_confirmed,
        POINT_SNAPSHOT_UPSERTED_KEY: handle_point_snapshot_upserted,
    }
    handler = handlers.get(routing_key)
    if handler is None:
        logger.warning("no handler for routing key %s — ignoring", routing_key)
        return
    handler(payload)


def should_ack(exc: BaseException) -> bool:
    """Ack poison-safe business errors; nack unexpected failures."""
    return isinstance(exc, (PointNotFoundError, ValueError))
