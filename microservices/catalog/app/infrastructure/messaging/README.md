# messaging

## Purpose
Subscribe to platform events and dispatch to catalog use cases.

## Consumers

| Routing key | Handler | Use case |
| ----------- | ------- | -------- |
| `reservation.confirmed` | `reservation_confirmed_handler` | `ApplyReservationConfirmedUseCase` |
| `points.snapshot.upserted` | `point_snapshot_upserted_handler` | `UpsertPointSnapshotUseCase` |

Snapshots from integration polling are the single state-update mechanism — there is no release scheduler; expired reservations are corrected by the next provider snapshot.

## Configuration

| Env | Default |
| --- | ------- |
| `CATALOG_RABBITMQ_URL` | `amqp://ev_user:ev_pass@localhost:5672/` |
| `CATALOG_EVENTS_EXCHANGE` | `platform.events` |
| `CATALOG_EVENTS_EXCHANGE_TYPE` | `topic` |
| `CATALOG_QUEUE_NAME` | `catalog.events` |
| `CATALOG_QUEUE_BINDINGS` | `reservation.confirmed,points.snapshot.upserted` |
| `CATALOG_RABBITMQ_DISABLED` | unset — set `true` to skip consumer locally |

Started from `main.py` lifespan (background thread). Same exchange as reservation publisher.
