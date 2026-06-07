# NTUA ECE SAAS 2026 PROJECT

## TEAM 22

Monorepo entry point that ties together the frontend, gateway, backend services, shared contracts, docs, tests, scripts, and infrastructure.

## Local startup

Copy `env.example` to `.env`, then start the implemented services and gateway:

```bash
docker compose up -d --build
```

The implemented service containers run `alembic upgrade head` on startup, so schema migrations are applied automatically when needed.
Compose also runs a one-shot `postgres-init` service before the apps start. It ensures the `accounts`, `catalog`, `reservation`, and `integration` databases exist even when the Postgres volume already exists.

The API Gateway is exposed locally at `http://localhost:8080` and proxies to Accounts, Catalog, and Reservation over the Compose network. For local development only, service docs are also exposed directly:

- Accounts: `http://localhost:8001/docs`
- Catalog: `http://localhost:8002/docs`
- Reservation: `http://localhost:8003/docs`

In production, NGINX should expose only the Gateway. Frontend and analytics/billing services are still skeletons. The Integration service (port 8004) is fully implemented — it polls providers on a schedule and handles reservation callbacks — but is not proxied through the Gateway yet.
