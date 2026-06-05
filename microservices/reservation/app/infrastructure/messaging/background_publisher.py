from __future__ import annotations

import logging
import threading

from app.application.ports import EventPublisher

logger = logging.getLogger(__name__)


class BackgroundEventPublisher:
    """Fire-and-forget wrapper so HTTP handlers are not blocked by RabbitMQ."""

    def __init__(self, delegate: EventPublisher) -> None:
        self._delegate = delegate

    def publish(self, topic: str, payload: dict) -> None:
        thread = threading.Thread(
            target=self._publish_safe,
            args=(topic, payload),
            daemon=True,
            name=f"event-publish-{topic}",
        )
        thread.start()

    def _publish_safe(self, topic: str, payload: dict) -> None:
        try:
            self._delegate.publish(topic, payload)
        except Exception:
            logger.exception("failed to publish event %s", topic)
