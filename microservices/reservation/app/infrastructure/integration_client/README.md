# 🛠️ integration_client

## 🎯 Purpose

**Synchronous HTTP** from reservation → integration during create.

`POST {INTEGRATION_BASE_URL}/reservation_requested` with full reservation JSON, **blocking until integration responds**. The response body decides the outcome:

```json
{"status": "confirmed"}
```

or

```json
{"status": "failed"}
```

Transport errors, timeouts, and unexpected bodies are logged and treated as **failed** — the client never raises to the caller.

## Configuration

- `INTEGRATION_BASE_URL` (default `http://localhost:8004`)
- `INTEGRATION_TIMEOUT_SECONDS` (default `30`)

## 📄 Files

- `http_integration_client.py` — production adapter
- Port: `application/ports/integration_client.py` (`request_reservation(reservation) -> bool`)
