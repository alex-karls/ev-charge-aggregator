# 🛠️ messaging

## Publishers

| Class | Role |
| ----- | ---- |
| `RabbitMqEventPublisher` | `platform.events` topic exchange (env: `RESERVATION_RABBITMQ_URL`) |
| `NullEventPublisher` | no-op when `RESERVATION_RABBITMQ_DISABLED=true` |
| `BackgroundEventPublisher` | fire-and-forget wrapper (used in API) |

## Routing keys (published by reservation)

- `reservation.added` — once per reservation, after integration response and final status apply (`confirmed` or `failed` in payload)

Schema: `shared/contracts/events/reservation.added.schema.json`
