# API Gateway Route Map

The API Gateway is the public HTTP facade for the EV Charging platform. It
validates requests, verifies JWTs for protected routes, enforces role checks,
forwards `X-Request-ID`, and proxies to private services over HTTP.

## Health

| Method | Gateway path | Auth | Upstream | Notes |
|---|---|---|---|---|
| `GET` | `/health/live` | Public | none | Gateway process liveness. |
| `GET` | `/health` | Public | service `/health` endpoints | Aggregates Accounts, Catalog, Reservation, Integration, and Analytics/Billing. |

## Accounts

| Method | Gateway path | Auth | Upstream |
|---|---|---|---|
| `POST` | `/consumers/signup` | Public | Accounts `/consumers/signup` |
| `POST` | `/consumers/google` | Public | Accounts `/consumers/google` |
| `POST` | `/providers/signup` | Public | Accounts `/providers/signup` |
| `POST` | `/operators/signup` | Public, body secret enforced by Accounts | Accounts `/operators/signup` |
| `POST` | `/auth/signin` | Public | Accounts `/auth/signin` |
| `GET` | `/auth/me` | Any authenticated user | Accounts `/auth/me` |

## Catalog

| Method | Gateway path | Auth | Upstream |
|---|---|---|---|
| `GET` | `/points` | Public | Catalog `/points` |
| `GET` | `/points/{point_id}` | Public | Catalog `/points/{point_id}` |

## Reservations

| Method | Gateway path | Auth | Upstream | Notes |
|---|---|---|---|---|
| `POST` | `/reservations` | `consumer` | Reservation `/reservations` | Gateway forwards JWT `sub` as `account_id`; Reservation is expected to migrate this field to universal user IDs. |
| `GET` | `/reservations/{reservation_id}` | Any authenticated user | Reservation `/reservations/{reservation_id}` | Ownership filtering belongs in Reservation once identity migration is complete. |

The internal Reservation confirm/fail endpoints are intentionally not exposed
as public Gateway routes.

## Provisional Integration Contracts

| Method | Gateway path | Auth | Upstream | Notes |
|---|---|---|---|---|
| `POST` | `/integrations/openapi` | `provider` | Integration `/integrations/openapi` | Multipart `yaml_file`; Gateway validates YAML and OpenAPI 3.x shape before proxying. |
| `DELETE` | `/integrations/{integration_id}` | `provider` | Integration `/integrations/{integration_id}` | Ownership enforcement belongs in Integration. |

TODO: Integration service is not implemented yet; contracts may evolve.

## Provisional Analytics/Billing Contracts

| Method | Gateway path | Auth | Upstream |
|---|---|---|---|
| `GET` | `/provider/analytics?from=...&to=...` | `provider` | Analytics/Billing `/provider/analytics` |
| `GET` | `/provider/dashboard` | `provider` | Analytics/Billing `/provider/dashboard` |
| `GET` | `/provider/invoices` | `provider` | Analytics/Billing `/provider/invoices` |
| `GET` | `/operator/dashboard` | `operator` | Analytics/Billing `/operator/dashboard` |
| `GET` | `/operator/system-health` | `operator` | Gateway health aggregation |

TODO: Analytics/Billing service is not implemented yet; response schemas are
provisional and may change once billing and analytics requirements are final.
