# 📁 events

## 🎯 Purpose
Inbound event payloads the catalog consumes: `points.snapshot.upserted`, `reservation.confirmed`.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Frozen dataclass payloads (`PointSnapshotUpserted`, `ReservationConfirmed`).
- **❌ Forbidden:** Broker transport, JSON parsing, or publishing logic.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** `infrastructure/messaging/` handlers and `application/use_cases/` (`execute(event)`).
- **⬇️ Calls Down To:** Shared event schemas in `shared/contracts/events/`.

## 📄 Key Components
- `point_snapshot_upserted.py` — integration snapshot fields (handler TODO after shared contract)
- `reservation_confirmed.py` — `point_id`, `reservation_end_time` (handler ✅ in `infrastructure/messaging/`)

| Routing key | Handler |
| ----------- | ------- |
| `reservation.confirmed` | ✅ `reservation_confirmed_handler.py` |
| `points.snapshot.upserted` | TODO when `points.snapshot.upserted.schema.json` is finalized |
