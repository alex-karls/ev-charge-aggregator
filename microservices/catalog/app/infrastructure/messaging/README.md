# 🛠️ messaging

RabbitMQ consumer for catalog inbound events on `platform.events` (topic).

## Handlers

| Routing key | Module | Use case |
| ----------- | ------ | -------- |
| `points.snapshot.upserted` | `point_snapshot_upserted_handler` | `UpsertPointSnapshotUseCase` |
| `reservation.added` | `reservation_added_handler` | `ApplyReservationAddedUseCase` (confirmed only) |

`reservation.added` with `status=failed` is acked with no catalog change.

## Env

| Variable | Default |
| -------- | ------- |
| `CATALOG_RABBITMQ_URL` | required unless disabled |
| `CATALOG_RABBITMQ_DISABLED` | `false` |
| `CATALOG_EVENTS_EXCHANGE` | `platform.events` |
| `CATALOG_EVENTS_EXCHANGE_TYPE` | `topic` |
| `CATALOG_QUEUE_BINDINGS` | `reservation.added,points.snapshot.upserted` |
