# 🛠️ integration_client

## 🎯 Purpose

**Fire-and-forget HTTP** from reservation → integration after create.

`POST {INTEGRATION_BASE_URL}/reservation_requested` with full reservation JSON runs in a **background thread**. Failures are logged only; `POST /reservations` still returns `requested`.

Integration then calls back:

- `POST /reservations/confirmed/{reservation_id}`
- `POST /reservations/failed/{reservation_id}`

## Configuration

`INTEGRATION_BASE_URL` (default `http://localhost:8004`).

## 📄 Files

- `http_integration_client.py` — production adapter
- Port: `application/ports/integration_client.py`
