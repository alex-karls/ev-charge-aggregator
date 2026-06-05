# messaging

## Purpose
Subscribe to platform events and dispatch to catalog use cases.

## Consumers

| Routing key | Handler | Use case |
| ----------- | ------- | -------- |
| `reservation.confirmed` | `reservation_confirmed_handler` | `ApplyReservationConfirmedUseCase` |
| `points.snapshot.upserted` | TODO (after shared contract) | `UpsertPointSnapshotUseCase` |

## Configuration

| Env | Default |
| --- | ------- |
| `CATALOG_RABBITMQ_URL` | `amqp://ev_user:ev_pass@localhost:5672/` |
| `CATALOG_EVENTS_EXCHANGE` | `platform.events` |
| `CATALOG_EVENTS_EXCHANGE_TYPE` | `topic` |
| `CATALOG_QUEUE_NAME` | `catalog.events` |
| `CATALOG_QUEUE_BINDINGS` | `reservation.confirmed` |
| `CATALOG_RABBITMQ_DISABLED` | unset — set `true` to skip consumer locally |

Started from `main.py` lifespan (background thread). Same exchange as reservation publisher.
