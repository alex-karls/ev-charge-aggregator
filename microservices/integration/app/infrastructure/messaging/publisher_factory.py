from __future__ import annotations

import os

from app.application.ports import EventPublisher
from app.infrastructure.messaging.null_publisher import NullEventPublisher
from app.infrastructure.messaging.rabbitmq_publisher import RabbitMqEventPublisher


def get_publisher() -> EventPublisher:
    if os.getenv("INTEGRATION_RABBITMQ_DISABLED", "").lower() in {"1", "true", "yes"}:
        return NullEventPublisher()
    return RabbitMqEventPublisher.from_env()
