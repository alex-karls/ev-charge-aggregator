from __future__ import annotations

from typing import Protocol


class EventPublisher(Protocol):
    """Publish domain events to the message bus (routing key = event name)."""

    def publish(self, topic: str, payload: dict) -> None:
        """Publish JSON-serializable payload to the given routing key."""
