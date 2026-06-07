from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


class NullEventConsumer:
    """No-op consumer for local dev without RabbitMQ."""

    def start(self) -> None:
        logger.info("Integration RabbitMQ consumer disabled (INTEGRATION_RABBITMQ_DISABLED)")

    def stop(self) -> None:
        return None
