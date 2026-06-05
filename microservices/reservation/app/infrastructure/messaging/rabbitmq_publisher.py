from __future__ import annotations

import json
import os

import pika

from app.application.ports import EventPublisher

DEFAULT_AMQP_URL = "amqp://ev_user:ev_pass@localhost:5672/"
DEFAULT_EXCHANGE = "platform.events"


class RabbitMqEventPublisher:
    """Topic exchange publisher (same pattern as accounts service)."""

    def __init__(
        self,
        amqp_url: str,
        exchange: str,
        exchange_type: str = "topic",
    ) -> None:
        self._amqp_url = amqp_url
        self._exchange = exchange
        self._exchange_type = exchange_type

    @classmethod
    def from_env(cls) -> RabbitMqEventPublisher:
        amqp_url = os.getenv("RESERVATION_RABBITMQ_URL", DEFAULT_AMQP_URL)
        exchange = os.getenv("RESERVATION_EVENTS_EXCHANGE", DEFAULT_EXCHANGE)
        exchange_type = os.getenv("RESERVATION_EVENTS_EXCHANGE_TYPE", "topic")
        return cls(amqp_url=amqp_url, exchange=exchange, exchange_type=exchange_type)

    def publish(self, topic: str, payload: dict) -> None:
        params = pika.URLParameters(self._amqp_url)
        connection = pika.BlockingConnection(params)
        try:
            channel = connection.channel()
            channel.exchange_declare(
                exchange=self._exchange,
                exchange_type=self._exchange_type,
                durable=True,
            )
            body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
            channel.basic_publish(
                exchange=self._exchange,
                routing_key=topic,
                body=body,
                properties=pika.BasicProperties(content_type="application/json"),
            )
        finally:
            connection.close()
