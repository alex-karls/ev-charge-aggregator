# 📁 events

Bus payload types (`shared/contracts/events/*.schema.json`). Each has `to_payload()` for RabbitMQ.

| Type | Routing key | Consumers |
| ---- | ----------- | --------- |
| `ReservationRequested` | `reservation.requested` | analytics & billing |
| `ReservationConfirmed` | `reservation.confirmed` | catalog (slim consumer type) |
| `ReservationFailed` | `reservation.failed` | TBD |

Built from `Reservation` via `to_requested_event()`, `to_confirmed_event()`, `to_failed_event()`.

Apply use cases only need `reservation_id`; event types are for **publish** after status change.
