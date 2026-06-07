from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


class NullEventPublisher:
    """No-op publisher for local dev without RabbitMQ."""

    def publish(self, topic: str, payload: dict) -> None:
        logger.debug("NullEventPublisher: %s %s", topic, payload)
