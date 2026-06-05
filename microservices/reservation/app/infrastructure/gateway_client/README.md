# 🛠️ gateway_client

## 🎯 Purpose (reservation team)

Fire-and-forget HTTP **outbound** calls so the API gateway can push status updates to connected clients.

**Inbound gateway routes are not implemented here** — owned by the gateway microservice team.

## Expected contract (coordinate with gateway team)

After integration callbacks on reservation:

| When | Method | Path (default) | Body |
| ---- | ------ | ---------------- | ---- |
| Confirmed | `POST` | `/internal/reservations/confirmed/{reservation_id}` | full reservation JSON |
| Failed | `POST` | `/internal/reservations/failed/{reservation_id}` | full reservation JSON |

Env: `GATEWAY_BASE_URL` (default `http://localhost:8000`).

Failures are logged only; confirm/fail API responses are unaffected.
