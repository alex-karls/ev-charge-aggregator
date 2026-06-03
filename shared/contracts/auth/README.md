Purpose
- Define the canonical JWT token claim set and RBAC roles used across services.

Contract
- Token JSON Schema: `token.schema.json` (machine-readable JSON Schema for tokens).
- Responsibility: `accounts` service issues tokens; `gateway` and services MUST validate against this schema.

How to use
- Service implementers: import `token.schema.json` to validate incoming tokens (after JWT decode).
- Tests: include unit tests that validate issued tokens conform to the schema and that middleware rejects non-conforming tokens.

Notes
- Keep backwards-compatible changes additive (new optional claims). Remove claims only with coordinated rollout.
# 🛠️ auth

## 🎯 Purpose
JWT claim and RBAC contract notes shared by the gateway and services.

## 🚀 How to Use This Directory
- Update these notes when you add roles or claims.
- Keep the role names aligned with the frontend shell and gateway middleware.

## 📄 Key Files/Subfolders
- `README.md`: Canonical auth contract notes.
