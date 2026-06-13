# 📁 events

Inbound event payloads the catalog consumes: `points.snapshot.upserted`, `reservation.added`.

## Rules

- **✅ Allowed:** Frozen dataclass payloads (`PointSnapshotUpserted`, `ReservationAdded`).
- **❌ Not here:** RabbitMQ wiring, handlers, or persistence.

## Files

- `point_snapshot_upserted.py` — provider point sync from integration
- `reservation_added.py` — `point_id`, `status` (`confirmed` | `failed`)

| Routing key | Handler |
| ----------- | ------- |
| `points.snapshot.upserted` | ✅ `point_snapshot_upserted_handler.py` |
| `reservation.added` | ✅ `reservation_added_handler.py` |
