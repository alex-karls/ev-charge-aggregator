from __future__ import annotations

import os

from app.infrastructure.messaging.null_consumer import NullEventConsumer
from app.infrastructure.messaging.rabbitmq_consumer import RabbitMqEventConsumer


def create_event_consumer() -> NullEventConsumer | RabbitMqEventConsumer:
    if os.getenv("ANALYTICS_BILLING_RABBITMQ_DISABLED", "").lower() in {
        "1",
        "true",
        "yes",
    }:
        return NullEventConsumer()
    return RabbitMqEventConsumer.from_env()
