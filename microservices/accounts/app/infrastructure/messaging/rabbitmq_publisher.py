import json
import os

import pika

from ...application.interfaces import EventPublisher


class RabbitMqEventPublisher(EventPublisher):
    def __init__(self, amqp_url: str, exchange: str, exchange_type: str = "topic") -> None:
        self._amqp_url = amqp_url
        self._exchange = exchange
        self._exchange_type = exchange_type

    @classmethod
    def from_env(cls) -> "RabbitMqEventPublisher":
        amqp_url = os.getenv("ACCOUNTS_RABBITMQ_URL")
        if not amqp_url:
            raise ValueError("ACCOUNTS_RABBITMQ_URL is required")
        exchange = os.getenv("ACCOUNTS_EVENTS_EXCHANGE", "accounts.events")
        exchange_type = os.getenv("ACCOUNTS_EVENTS_EXCHANGE_TYPE", "topic")
        return cls(amqp_url=amqp_url, exchange=exchange, exchange_type=exchange_type)

    def publish(self, topic: str, payload: dict) -> None:
        params = pika.URLParameters(self._amqp_url)
        connection = pika.BlockingConnection(params)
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
        connection.close()


class NullEventPublisher(EventPublisher):
    def publish(self, topic: str, payload: dict) -> None:
        return None
