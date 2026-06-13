# 🛠️ analytics_billing

## 🎯 Purpose
Usage aggregation, pricing, and charge computation. This service owns its own schema, migrations, and event behavior, so the team can change it without touching other domains.

## 🚀 How to Use This Directory
- Work inside this service only when the feature belongs to its domain boundary.
- Keep its API, use cases, domain, and infrastructure separate from other services.

## 📄 Key Files/Subfolders
- `app/`: Clean Architecture implementation.
- `migrations/`: Service-level schema changes.
- `tests/`: Service test suite.

---

## Local dev

```powershell
pip install -r requirements.txt
alembic upgrade head
uvicorn main:app --reload --port 8005
```

Tests:

```powershell
..\..\.venv\Scripts\pytest.exe tests -v
```

---

## Docker (compose)

From repo root (port **8005**). Requires `.env` at repo root (`Copy-Item env.example .env`). Compose `environment:` overrides `DATABASE_URL` and RabbitMQ URL for the Docker network.

```powershell
docker compose up -d --build analytics-billing
```

Migrations run automatically on container start. To run manually:

```powershell
docker compose exec analytics-billing alembic upgrade head
```

Compose sets `DATABASE_URL` → `postgres:5432/analytics_billing` and `ANALYTICS_BILLING_RABBITMQ_URL` → `rabbitmq:5672`. Stop local uvicorn first if port 8005 is already in use.

**Existing local Postgres volume:** if `analytics_billing` DB is missing, recreate the volume or create the DB manually — init runs only on empty data dir.
