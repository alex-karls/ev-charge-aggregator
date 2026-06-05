# 🛠️ reservation

## 🎯 Purpose
Reservation lifecycle, conflict prevention, and reservation state. This service owns its own schema, migrations, and event behavior, so the team can change it without touching other domains.

## 🚀 How to Use This Directory
- Work inside this service only when the feature belongs to its domain boundary.
- Keep its API, use cases, domain, and infrastructure separate from other services.

## 📄 Key Files/Subfolders
- `app/`: Clean Architecture implementation.
- `migrations/`: Service-level schema changes.
- `tests/`: Service test suite.
- `reservation_draft.md`: Implementation plan and architecture notes.

---

## Local development (Windows / PowerShell)

Python venv lives at **repo root**: `saas26-22/.venv`  
From this folder (`microservices/reservation`), use **`..\..\.venv\Scripts\...`** (two `..`, not three).

### 1. Infrastructure (repo root)

```powershell
cd <repo-root>
docker compose up -d postgres rabbitmq
```

Create DB once (if it does not exist):

```powershell
docker exec ev-postgres psql -U ev_user -d postgres -c "CREATE DATABASE reservation;"
```

### 2. Environment variables (per terminal session)

**Minimum (API + Postgres):**

```powershell
cd microservices\reservation

$env:DATABASE_URL = "postgresql+psycopg2://ev_user:ev_pass@localhost:5432/reservation"
```

**Without RabbitMQ** (recommended for first smoke test):

```powershell
$env:RESERVATION_RABBITMQ_DISABLED = "true"
```

**With RabbitMQ publish** (remove `RESERVATION_RABBITMQ_DISABLED` and set):

```powershell
$env:RESERVATION_RABBITMQ_URL = "amqp://ev_user:ev_pass@localhost:5672/"
$env:RESERVATION_EVENTS_EXCHANGE = "platform.events"
```

Root `env.example` documents reservation RabbitMQ vars only. Integration/gateway URLs use code defaults (`:8004` / `:8000`) — owned by other teams.

### 3. Migrations

```powershell
# still in microservices\reservation, DATABASE_URL set
..\..\.venv\Scripts\alembic.exe upgrade head
```

### 4. Run API (host port **8003**)

```powershell
..\..\.venv\Scripts\uvicorn.exe main:app --reload --port 8003
```

- Health: http://localhost:8003/health  
- Swagger: http://localhost:8003/docs  

### 5. Quick smoke test (second terminal)

```powershell
$body = @{
  point_id = 101
  provider_id = 1
  account_id = 42
  reservation_start_time = "2026-06-15T10:00:00+03:00"
  reservation_end_time = "2026-06-15T12:00:00+03:00"
} | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri "http://localhost:8003/reservations" -Body $body -ContentType "application/json"
```

Simulate integration callback (replace `1` with returned `reservation_id`):

```powershell
Invoke-RestMethod -Method Post -Uri "http://localhost:8003/reservations/confirmed/1"
Invoke-RestMethod -Uri "http://localhost:8003/reservations/1"
```

### 6. Unit tests

```powershell
..\..\.venv\Scripts\pytest.exe tests -v
```

---

## API summary

| Method | Path | Caller |
|--------|------|--------|
| `GET` | `/health` | anyone |
| `POST` | `/reservations` | gateway / frontend |
| `GET` | `/reservations/{id}` | gateway / frontend |
| `POST` | `/reservations/confirmed/{id}` | integration |
| `POST` | `/reservations/failed/{id}` | integration |

Bus events published: `reservation.requested`, `reservation.confirmed`, `reservation.failed` — see `shared/contracts/events/`.

---

## Docker (compose)

From repo root (same ports **8003**). Requires `.env` at repo root (`Copy-Item env.example .env`). Compose `environment:` overrides `DATABASE_URL` and RabbitMQ URL for the Docker network.

```powershell
docker compose up -d --build reservation
```

Run migrations once inside the container:

```powershell
docker compose exec reservation alembic upgrade head
```

Compose sets `DATABASE_URL` → `postgres:5432` and `RESERVATION_RABBITMQ_URL` → `rabbitmq:5672`. Stop local uvicorn first if port 8003 is already in use.
