from __future__ import annotations

import json
import logging
import os
import threading
import time
from collections.abc import Callable

import pika
from pika.adapters.blocking_connection import BlockingChannel

from app.infrastructure.messaging.event_dispatcher import dispatch_event, should_ack

logger = logging.getLogger(__name__)

DEFAULT_AMQP_URL = "amqp://ev_user:ev_pass@localhost:5672/"
DEFAULT_EXCHANGE = "platform.events"
DEFAULT_QUEUE = "analytics-billing.events"
DEFAULT_BINDINGS = ("reservation.added",)


class RabbitMqEventConsumer:
    """Background thread consumer on platform.events (topic)."""

    def __init__(
        self,
        amqp_url: str,
        exchange: str,
        queue_name: str,
        binding_keys: tuple[str, ...],
        exchange_type: str = "topic",
        on_event: Callable[[str, dict], None] | None = None,
    ) -> None:
        self._amqp_url = amqp_url
        self._exchange = exchange
        self._exchange_type = exchange_type
        self._queue_name = queue_name
        self._binding_keys = binding_keys
        self._on_event = on_event or dispatch_event
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None
        self._connection: pika.BlockingConnection | None = None
        self._connection_lock = threading.Lock()

    @classmethod
    def from_env(cls) -> RabbitMqEventConsumer:
        amqp_url = os.getenv("ANALYTICS_BILLING_RABBITMQ_URL", DEFAULT_AMQP_URL)
        exchange = os.getenv("ANALYTICS_BILLING_EVENTS_EXCHANGE", DEFAULT_EXCHANGE)
        exchange_type = os.getenv("ANALYTICS_BILLING_EVENTS_EXCHANGE_TYPE", "topic")
        queue_name = os.getenv("ANALYTICS_BILLING_QUEUE_NAME", DEFAULT_QUEUE)
        raw_bindings = os.getenv(
            "ANALYTICS_BILLING_QUEUE_BINDINGS", ",".join(DEFAULT_BINDINGS)
        )
        binding_keys = tuple(
            key.strip() for key in raw_bindings.split(",") if key.strip()
        )
        return cls(
            amqp_url=amqp_url,
            exchange=exchange,
            queue_name=queue_name,
            binding_keys=binding_keys or DEFAULT_BINDINGS,
            exchange_type=exchange_type,
        )

    def start(self) -> None:
        if self._thread is not None and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._run_loop,
            daemon=True,
            name="analytics-billing-rabbitmq-consumer",
        )
        self._thread.start()
        logger.info(
            "Started analytics-billing RabbitMQ consumer (queue=%s, bindings=%s)",
            self._queue_name,
            self._binding_keys,
        )

    def stop(self) -> None:
        self._stop_event.set()
        with self._connection_lock:
            connection = self._connection
            if connection is not None and connection.is_open:
                try:
                    connection.close()
                except Exception:
                    logger.exception("error closing RabbitMQ connection")
        if self._thread is not None:
            self._thread.join(timeout=5)
        logger.info("Stopped analytics-billing RabbitMQ consumer")

    def _run_loop(self) -> None:
        while not self._stop_event.is_set():
            try:
                self._consume_once()
            except Exception:
                if self._stop_event.is_set():
                    break
                logger.exception(
                    "analytics-billing consumer disconnected; retrying in 5s"
                )
                time.sleep(5)

    def _consume_once(self) -> None:
        params = pika.URLParameters(self._amqp_url)
        connection = pika.BlockingConnection(params)
        with self._connection_lock:
            self._connection = connection
        try:
            channel = connection.channel()
            self._declare_topology(channel)
            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(
                queue=self._queue_name,
                on_message_callback=self._on_message,
                auto_ack=False,
            )
            channel.start_consuming()
        finally:
            with self._connection_lock:
                self._connection = None
            if connection.is_open:
                connection.close()

    def _declare_topology(self, channel: BlockingChannel) -> None:
        channel.exchange_declare(
            exchange=self._exchange,
            exchange_type=self._exchange_type,
            durable=True,
        )
        channel.queue_declare(queue=self._queue_name, durable=True)
        for routing_key in self._binding_keys:
            channel.queue_bind(
                exchange=self._exchange,
                queue=self._queue_name,
                routing_key=routing_key,
            )

    def _on_message(
        self,
        channel: BlockingChannel,
        method: pika.spec.Basic.Deliver,
        _properties: pika.BasicProperties,
        body: bytes,
    ) -> None:
        routing_key = method.routing_key or ""
        try:
            payload = json.loads(body.decode("utf-8"))
            if not isinstance(payload, dict):
                raise ValueError("event payload must be a JSON object")
            self._on_event(routing_key, payload)
            channel.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as exc:
            if should_ack(exc):
                logger.warning(
                    "business error handling %s: %s — acking",
                    routing_key,
                    exc,
                )
                channel.basic_ack(delivery_tag=method.delivery_tag)
            else:
                logger.exception("failed to handle %s", routing_key)
                channel.basic_nack(
                    delivery_tag=method.delivery_tag,
                    requeue=False,
                )
