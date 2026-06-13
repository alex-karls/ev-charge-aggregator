# 📁 events

Bus payload types (`shared/contracts/events/*.schema.json`). Each has `to_payload()` for RabbitMQ.

| Type | Routing key | Consumers |
| ---- | ----------- | --------- |
| `ReservationAdded` | `reservation.added` | analytics & billing, catalog (confirmed → mark reserved) |

Built from `Reservation` via `to_added_event()` after integration returns **confirmed** or **failed**.

Publish happens once in `POST /reservations`, immediately after the synchronous integration call and status apply.
