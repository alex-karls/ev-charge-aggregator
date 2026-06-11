# 🛠️ messaging

## Publishers

| Class | Role |
| ----- | ---- |
| `RabbitMqEventPublisher` | `platform.events` topic exchange (env: `RESERVATION_RABBITMQ_URL`) |
| `NullEventPublisher` | no-op when `RESERVATION_RABBITMQ_DISABLED=true` |
| `BackgroundEventPublisher` | fire-and-forget wrapper (used in API) |

## Routing keys (published by reservation)

- `reservation.requested` — after save in `POST /reservations`
- `reservation.confirmed` — when integration's synchronous response is `confirmed`
- `reservation.failed` — when integration's synchronous response is `failed` (or unreachable)

Schemas: `shared/contracts/events/reservation.*.schema.json`
