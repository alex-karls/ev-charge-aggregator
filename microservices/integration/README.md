# integration

Provider polling, normalization, and canonical snapshot syncing. This service owns its own schema, migrations, and event behaviour.

---


### 0. One-time setup (repo root)

```powershell
# venv lives at repo root — create it once if it does not exist
python -m venv .venv
.venv\Scripts\pip install -r microservices\integration\requirements.txt
```

### 1. Start infrastructure

```powershell
# from repo root
docker compose up -d postgres rabbitmq
```

The `postgres-init` container creates all databases (including `integration`) automatically on first run.

### 2. Run migrations

```powershell
cd microservices\integration
$env:DATABASE_URL = "postgresql+psycopg2://ev_user:ev_pass@localhost:5432/integration"
..\..\..\.venv\Scripts\alembic.exe upgrade head
```

### 3. Seed one provider endpoint

Without a row in `api_info` the scheduler has nothing to poll and `/points` returns empty.

```powershell
docker exec ev-postgres psql -U ev_user -d integration -c "
INSERT INTO api_info (api_key, api_base_url, endpoint_name, provider_id)
VALUES ('YOUR_API_KEY', 'https://davinci.softlab.ntua.gr/saas26', 'bluePlug', 1)
ON CONFLICT DO NOTHING;"
```

Repeat for `redPlug` (provider_id 2) and `greenPlug` (provider_id 3) with the same `api_base_url`.
`endpoint_name` must match the adapter slug exactly: `redPlug`, `greenPlug`, or `bluePlug`.

### 4. Run the service

**Without RabbitMQ** (quickest smoke test — polling runs but events are dropped):

```powershell
$env:DATABASE_URL                  = "postgresql+psycopg2://ev_user:ev_pass@localhost:5432/integration"
$env:INTEGRATION_RABBITMQ_DISABLED = "true"

..\..\..\.venv\Scripts\uvicorn.exe main:app --reload --port 8004
```

**With RabbitMQ** (full mode — events actually published to `platform.events`):

```powershell
$env:DATABASE_URL             = "postgresql+psycopg2://ev_user:ev_pass@localhost:5432/integration"
$env:INTEGRATION_RABBITMQ_URL = "amqp://ev_user:ev_pass@localhost:5672/"
$env:RESERVATION_BASE_URL     = "http://localhost:8003"

..\..\..\.venv\Scripts\uvicorn.exe main:app --reload --port 8004
```

### 5. Verify

```powershell
# Health
Invoke-RestMethod http://localhost:8004/health
# Expected: {"status":"ok"}

# Points (calls real provider — empty or 500 if key is wrong, both are fine)
Invoke-RestMethod http://localhost:8004/points

# Manual reservation handshake
$body = @{
    reservation_id         = 1
    point_id               = 42
    provider_id            = 1
    account_id             = "usr_test"
    reservation_start_time = "2026-06-10T10:00:00+00:00"
    reservation_end_time   = "2026-06-10T12:00:00+00:00"
} | ConvertTo-Json

Invoke-RestMethod -Method Post `
    -Uri http://localhost:8004/reservation_requested `
    -Body $body -ContentType "application/json"
# Expected: {"reservation_id":1,"status":"processed",...}
# (or 404 if provider_id has no row in api_info)
```

### 6. Verify RabbitMQ events (with RabbitMQ enabled)

Open the management UI at **http://localhost:15672** (login: `ev_user` / `ev_pass`).

To watch `points.snapshot.upserted` events arrive in real time:

1. Go to **Queues** → **Add a new queue** → name it `test.integration` → click **Add queue**
2. Click into the new queue → **Bindings** → bind from exchange `platform.events` with routing key `points.snapshot.upserted`
3. Wait for the next poll cycle (default 5 min) or trigger one manually:

```powershell
# Force an immediate poll via the Swagger UI at http://localhost:8004/docs
# or wait — check logs for "published N points"
docker compose logs -f integration
```

4. Go back to the queue → **Get messages** — you should see one message per charging point.

### 7. Run unit tests (no infrastructure needed)

```powershell
cd microservices\integration
..\..\..\.venv\Scripts\pytest.exe tests -v
```

Expected output: all green, no database or broker required.

---

## Docker compose (all services)

```powershell
# from repo root — migrations run automatically on container startup
docker compose up -d --build

# seed a provider (replace YOUR_API_KEY)
docker compose exec postgres psql -U ev_user -d integration -c "
INSERT INTO api_info (api_key, api_base_url, endpoint_name, provider_id)
VALUES ('YOUR_API_KEY', 'https://davinci.softlab.ntua.gr/saas26', 'bluePlug', 1)
ON CONFLICT DO NOTHING;"

# tail logs
docker compose logs -f integration
```

Swagger UI available at http://localhost:8004/docs once the container is healthy.

---

## Environment variables

| Variable | Default (local) | Docker compose override |
|---|---|---|
| `DATABASE_URL` | `postgresql+psycopg2://ev_user:ev_pass@localhost:5432/integration` | `postgres:5432/integration` |
| `INTEGRATION_RABBITMQ_URL` | `amqp://ev_user:ev_pass@rabbitmq:5672/` | `rabbitmq:5672` |
| `INTEGRATION_RABBITMQ_DISABLED` | unset | unset |
| `INTEGRATION_EVENTS_EXCHANGE` | `platform.events` | `platform.events` |
| `RESERVATION_BASE_URL` | `http://localhost:8003` | `http://reservation:8003` |
| `INTEGRATION_POLL_INTERVAL_MINUTES` | `5` | `5` |

---

## Key files

```
app/
  application/use_cases/
    poll_provider_points.py               scheduler job: fetch → normalize → publish
    handle_reservation_requested.py       provider reserve → confirm/fail callback
  infrastructure/
    adapters/
      blue_plug_adapter.py                HTTP calls + normalization for bluePlug
      red_plug_adapter.py                 HTTP calls + normalization for redPlug
      green_plug_adapter.py               HTTP calls + normalization for greenPlug
      adapter_factory.py                  selects adapter by endpoint_name slug
    messaging/rabbitmq_publisher.py       synchronous publish to platform.events
    messaging/rabbitmq_consumer.py        subscription to reservation.requested
    scheduler/poll_scheduler.py           APScheduler job registration
    reservation_client/                   HTTP callbacks to reservation service
migrations/versions/
  20260606_0001_create_integration_tables.py
tests/unit/
  test_poll_provider_points.py
  test_handle_reservation_requested.py
```
