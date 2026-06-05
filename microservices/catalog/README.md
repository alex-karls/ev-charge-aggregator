# 🛠️ catalog

## 🎯 Purpose
Canonical charging point catalog and last-known status. This service owns its own schema, migrations, and event behavior, so the team can change it without touching other domains.

## 🚀 How to Use This Directory
- Work inside this service only when the feature belongs to its domain boundary.
- Keep its API, use cases, domain, and infrastructure separate from other services.

## 📄 Key Files/Subfolders
- `app/`: Clean Architecture implementation.
- `migrations/`: Service-level schema changes.
- `tests/`: Service test suite.
- `catalog_draft.md`: Implementation plan and architecture notes.

---

## Local development (Windows / PowerShell)

Python venv lives at **repo root**: `saas26-22/.venv`  
From this folder (`microservices/catalog`), use **`..\..\.venv\Scripts\...`** (two `..`, not three).

### 1. Infrastructure (repo root)

```powershell
cd <repo-root>
docker compose up -d postgres
```

Create DB once (if it does not exist):

```powershell
docker exec ev-postgres psql -U ev_user -d postgres -c "CREATE DATABASE catalog;"
```

Or set `POSTGRES_MULTIPLE_DATABASES=accounts,catalog,reservation` in `.env` before first Postgres init (see root `env.example`).

### 2. Environment variables (per terminal session)

```powershell
cd microservices\catalog

$env:DATABASE_URL = "postgresql+psycopg2://ev_user:ev_pass@localhost:5432/catalog"
```

Optional scheduler interval (default **2** minutes):

```powershell
$env:CATALOG_RELEASE_INTERVAL_MINUTES = "2"
```

Catalog is **read-only HTTP**; inbound updates arrive via RabbitMQ. Consumer for `reservation.confirmed` is enabled by default. Set `CATALOG_RABBITMQ_DISABLED=true` for HTTP-only local dev.

### 3. Migrations

```powershell
# still in microservices\catalog, DATABASE_URL set
..\..\.venv\Scripts\alembic.exe upgrade head
```

### 4. Run API (host port **8002**)

```powershell
..\..\.venv\Scripts\uvicorn.exe main:app --reload --port 8002
```

- Health: http://localhost:8002/health  
- Swagger: http://localhost:8002/docs  

APScheduler starts with the app and runs `ReleaseExpiredReservationsUseCase` on the configured interval.

### 5. Quick smoke test (second terminal)

Health and empty catalog:

```powershell
Invoke-RestMethod -Uri "http://localhost:8002/health"
Invoke-RestMethod -Uri "http://localhost:8002/points"
```

There is no `POST` API yet — seed one row for a fuller check (integration will eventually send `points.snapshot.upserted` via RabbitMQ):

```powershell
docker exec ev-postgres psql -U ev_user -d catalog -c @"
INSERT INTO catalog_points
  (point_id, provider_id, lon, lat, location_name, address, connector_type, status, capacity, kwhprice, provider_name)
VALUES
  (101, 1, 23.7275, 37.9838, 'Athens Center', 'Example St 1', 'CCS', 'available', 50, 0.42, 'EV Provider');
"@
```

Then:

```powershell
Invoke-RestMethod -Uri "http://localhost:8002/points/101"
Invoke-RestMethod -Uri "http://localhost:8002/points?status=available"
Invoke-RestMethod -Uri "http://localhost:8002/points/999"   # expect 404
```

### 6. Unit tests

```powershell
..\..\.venv\Scripts\pytest.exe tests -v
```

Uses `InMemoryChargingPointRepository` — no Postgres required.

---

## API summary

| Method | Path | Caller |
|--------|------|--------|
| `GET` | `/health` | anyone |
| `GET` | `/points` | gateway / frontend (search filters) |
| `GET` | `/points/{point_id}` | gateway / frontend |

Inbound bus events: `reservation.confirmed` ✅; `points.snapshot.upserted` TODO (after shared contract) — see `catalog_draft.md`.

---

## Docker (compose)

From repo root (same ports **8002**). Requires `.env` at repo root (`Copy-Item env.example .env`). Compose `environment:` overrides `DATABASE_URL` for the Docker network.

```powershell
docker compose up -d --build catalog
```

Run migrations once inside the container (same as accounts):

```powershell
docker compose exec catalog alembic upgrade head
```

Smoke: `Invoke-RestMethod -Uri "http://localhost:8002/health"`

Compose sets `DATABASE_URL` to `postgres:5432` on the internal network. Stop local uvicorn first if port 8002 is already in use.
