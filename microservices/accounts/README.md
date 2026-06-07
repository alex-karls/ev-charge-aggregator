# 🛠️ accounts

## 🎯 Purpose
Identity, role-based accounts, and JWT issuance. This service owns its own schema, migrations, and event behavior, so the team can change it without touching other domains.

## 🚀 How to Use This Directory
- Work inside this service only when the feature belongs to its domain boundary.
- Keep its API, use cases, domain, and infrastructure separate from other services.

## ✅ Local Development
- Copy root `env.example` to `.env` and fill required values.
- Start dependencies with Docker Compose.
- Run Alembic migrations before starting the service.
- Open Swagger UI at `/docs` and ReDoc at `/redoc`.

## 📄 Key Files/Subfolders
- `app/`: Clean Architecture implementation.
- `migrations/`: Service-level schema changes.
- `tests/`: Service test suite.

## 🔐 Environment
- `ACCOUNTS_DATABASE_URL`: required for Postgres persistence.
- `ACCOUNTS_JWT_SECRET`: required; shared secret for JWT signing. Unsafe defaults are local/dev/test only.
- `ACCOUNTS_JWT_ISSUER`: optional; defaults to `accounts`.
- `ACCOUNTS_JWT_ALGORITHM`: optional; defaults to `HS256`.
- `ACCOUNTS_JWT_TTL_SECONDS`: optional; defaults to `3600`.
- `ACCOUNTS_GOOGLE_CLIENT_ID`: optional; enables Google ID token verification.
- `ACCOUNTS_OPERATOR_SIGNUP_SECRET`: required unless local/dev `ACCOUNTS_OPERATOR_SIGNUP_OPEN=true` is set.
- `ACCOUNTS_OPERATOR_SIGNUP_OPEN`: optional local/dev escape hatch for open operator signup.
- `ACCOUNTS_EVENTS_ENABLED`: optional; defaults to `true`. Set `false` for intentional no-op publishing.
- `ACCOUNTS_RABBITMQ_URL`: required when event publishing is enabled.
- `ACCOUNTS_EVENTS_EXCHANGE`: optional; defaults to `platform.events`.
- `ACCOUNTS_EVENTS_EXCHANGE_TYPE`: optional; defaults to `topic`.
