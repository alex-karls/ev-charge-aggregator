from __future__ import annotations

import json
import logging
import os

import pika

DEFAULT_AMQP_URL = "amqp://ev_user:ev_pass@rabbitmq:5672/"
DEFAULT_EXCHANGE = "platform.events"

logger = logging.getLogger(__name__)


class RabbitMqEventPublisher:
    """Synchronous topic exchange publisher.

    Opens a fresh connection per call so it is safe to call from scheduler
    threads without shared connection state. For high-volume use, replace
    with a persistent channel.
    """

    def __init__(self, amqp_url: str, exchange: str, exchange_type: str = "topic") -> None:
        self._amqp_url = amqp_url
        self._exchange = exchange
        self._exchange_type = exchange_type

    @classmethod
    def from_env(cls) -> RabbitMqEventPublisher:
        amqp_url = os.getenv("INTEGRATION_RABBITMQ_URL", DEFAULT_AMQP_URL)
        exchange = os.getenv("INTEGRATION_EVENTS_EXCHANGE", DEFAULT_EXCHANGE)
        exchange_type = os.getenv("INTEGRATION_EVENTS_EXCHANGE_TYPE", "topic")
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
            body = json.dumps(payload, separators=(",", ":"), default=str).encode("utf-8")
            channel.basic_publish(
                exchange=self._exchange,
                routing_key=topic,
                body=body,
                properties=pika.BasicProperties(
                    content_type="application/json",
                    delivery_mode=2,  # persistent
                ),
            )
            logger.debug("published %s", topic)
        finally:
            connection.close()
