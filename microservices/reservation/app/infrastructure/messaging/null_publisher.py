from __future__ import annotations

from app.application.ports import EventPublisher


class NullEventPublisher:
    """No-op publisher when RabbitMQ is disabled for local dev."""

    def publish(self, topic: str, payload: dict) -> None:
        return None
