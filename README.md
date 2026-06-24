# NTUA ECE SAAS 2026 PROJECT

## Team 22 

This platform is an EV charging SaaS aggregator. It connects multiple charging providers through their external APIs, normalizes charger data into one catalog, and offers a single application where consumers can search and reserve chargers while providers and operators monitor usage, reservations, and billing.

## Project Folders

- Frontend SPA: [frontend](frontend)
- API Gateway: [gateway](gateway)
- Accounts service: [microservices/accounts](microservices/accounts)
- Catalog service: [microservices/catalog](microservices/catalog)
- Reservation service: [microservices/reservation](microservices/reservation)
- Integration service: [microservices/integration](microservices/integration)
- Analytics/Billing service: [microservices/analytics_billing](microservices/analytics_billing)
- Shared contracts: [shared/contracts](shared/contracts)
- Infrastructure: [infra](infra)
- Scripts: [scripts](scripts)
- Architecture files: [architecture](architecture)

## Features

- Aggregate charging stations from multiple provider APIs into one normalized catalog
- Manage consumer, provider, and operator access
- Search charging stations on a map with filters
- Reserve available charging points through a provider-confirmed booking flow
- Let providers connect charging network APIs and monitor usage
- Provide operator-level visibility into platform health and usage

## Dev Stack

- Frontend: React + Vite + TypeScript, served by Nginx
- API Gateway: FastAPI rev proxy
- Backend services: FastAPI, Python, SQLAlchemy, Alembic
- Databases: PostgreSQL
- Messaging: RabbitMQ
- Packaging/deployment: Docker Compose
- Tests: pytest for Python services/gateway

## Architecture

- Browser loads the SPA from the frontend Nginx container.
- Frontend API calls use same-origin paths and are proxied to the API Gateway.
- The API Gateway validates JWTs, enforces roles, normalizes selected requests, and proxies to internal services.
- Each microservice owns its own schema and migrations.
- Services communicate through HTTP for request/response flows and RabbitMQ for projection/event flows.

Main services:

- Accounts: users, roles, password hashing, Google auth, JWT issuance.
- Catalog: searchable charging point read model and latest charger status.
- Reservation: reservation lifecycle, overlap checks, provider confirmation, final reservation events.
- Integration: provider endpoint registration, external provider adapters, scheduled polling, point snapshot events.
- Analytics/Billing: point click tracking, provider/operator analytics, invoice calculation.
- Gateway: public routing, JWT validation, RBAC, upload validation, reverse proxy.
- Frontend: consumer, provider, and operator user interfaces.

Core event flow:

- Integration polls external providers and publishes `points.snapshot.upserted`.
- Catalog consumes point snapshots and upserts `catalog_points`.
- Reservation creates a reservation, calls Integration synchronously for provider confirmation, then publishes `reservation.added`.
- Catalog and Analytics/Billing consume `reservation.added` to update their read models.

## Security

- JWT access tokens, issued by Accounts and verified by Gateway.
- Roles are carried in JWT claims and enforced on protected gateway routes.
- Passwords are stored as bcrypt hashes.
- Pydantic schemas validate request and response payloads.
- Provider OpenAPI uploads are validated at the Gateway before being forwarded.
- Internal service ports are exposed in Compose only for local development and demo debugging.
- HTTPS termination at Nginx using certificates issued by a local CA (not yet implemented!)

## Quick Setup

### 1. Configure environment

```bash
cp env.example .env
```

Edit `.env` if needed. The default ports are set for team 22:


### 2. Start the platform

```bash
docker compose up -d --build
```

Compose runs a one-shot `postgres-init` service to create service databases, then each service runs `alembic upgrade head` before startup.

### 3. Check health

```bash
curl http://localhost:4422/health
docker compose ps
```

### 4. Access the app

- Frontend: `http://localhost:3322`
- Gateway OpenAPI docs: `http://localhost:4422/docs`
- RabbitMQ management: `http://localhost:12222`

## Demo Bootstrap (not yet implemented!)

For presentation setup, use the demo helper:

```bash
cp scripts/demo-bootstrap.env.example scripts/demo-bootstrap.env
# edit scripts/demo-bootstrap.env and set DEMO_PROVIDER_API_KEY
docker compose up -d --build
./scripts/demo-bootstrap.sh
```

The script registers demo providers, uploads provider API configuration, registers/signs in a demo consumer, and waits until chargers appear through the Gateway `/points` endpoint.

## Useful Commands

Clean all Compose containers and data volumes:

```bash
docker compose down -v --remove-orphans
```

Rebuild without deleting database/RabbitMQ volumes:

```bash
docker compose up -d --build
```

Tail service logs:

```bash
docker compose logs -f gateway
docker compose logs -f integration
docker compose logs -f catalog
```

Inspect service databases:

```bash
docker compose exec postgres psql -U ev_user -d accounts
docker compose exec postgres psql -U ev_user -d catalog
```