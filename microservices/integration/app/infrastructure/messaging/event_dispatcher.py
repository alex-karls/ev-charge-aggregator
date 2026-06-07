from __future__ import annotations

import logging
from collections.abc import Callable

from app.domain.errors import EndpointNotFoundError

logger = logging.getLogger(__name__)

MessageHandler = Callable[[dict], None]


def dispatch_event(routing_key: str, payload: dict) -> None:
    """Route incoming bus messages to the appropriate handler."""
    from app.infrastructure.messaging.reservation_requested_handler import (
        ROUTING_KEY as RESERVATION_REQUESTED_KEY,
        handle_reservation_requested,
    )

    handlers: dict[str, MessageHandler] = {
        RESERVATION_REQUESTED_KEY: handle_reservation_requested,
    }
    handler = handlers.get(routing_key)
    if handler is None:
        logger.warning("no handler for routing key %s — ignoring", routing_key)
        return
    handler(payload)


def should_ack(exc: BaseException) -> bool:
    """Business errors are acked; unexpected failures are nacked."""
    return isinstance(exc, (EndpointNotFoundError, ValueError))
