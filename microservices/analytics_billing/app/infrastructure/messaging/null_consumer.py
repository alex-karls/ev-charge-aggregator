from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


class NullEventConsumer:
    """No-op consumer when RabbitMQ is disabled for local dev."""

    def start(self) -> None:
        logger.info(
            "Analytics-billing RabbitMQ consumer disabled "
            "(ANALYTICS_BILLING_RABBITMQ_DISABLED)"
        )

    def stop(self) -> None:
        return None
