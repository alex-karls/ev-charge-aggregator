# 🛠️ messaging

## Publishers

| Class | Role |
| ----- | ---- |
| `RabbitMqEventPublisher` | `platform.events` topic exchange (env: `RESERVATION_RABBITMQ_URL`) |
| `NullEventPublisher` | no-op when `RESERVATION_RABBITMQ_DISABLED=true` |
| `BackgroundEventPublisher` | fire-and-forget wrapper (used in API) |

## Routing keys (published by reservation)

- `reservation.requested` — after `POST /reservations`
- `reservation.confirmed` — after integration callback confirm
- `reservation.failed` — after integration callback fail

Schemas: `shared/contracts/events/reservation.*.schema.json`
