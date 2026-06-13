# 🛠️ messaging

RabbitMQ consumer for inbound events on `platform.events` (topic).

## Handlers

| Routing key | Module | Use case |
| ----------- | ------ | -------- |
| `reservation.added` | `reservation_added_handler` | `ApplyReservationAddedUseCase` |

Point clicks are **not** consumed from the bus — gateway calls `POST /usage/point-clicked` synchronously.

## Env

| Variable | Default |
| -------- | ------- |
| `ANALYTICS_BILLING_RABBITMQ_URL` | required unless disabled |
| `ANALYTICS_BILLING_RABBITMQ_DISABLED` | `false` |
| `ANALYTICS_BILLING_EVENTS_EXCHANGE` | `platform.events` |
| `ANALYTICS_BILLING_EVENTS_EXCHANGE_TYPE` | `topic` |
| `ANALYTICS_BILLING_QUEUE_NAME` | `analytics-billing.events` |
| `ANALYTICS_BILLING_QUEUE_BINDINGS` | `reservation.added` |
