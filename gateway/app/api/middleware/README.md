# 📁 middleware

## 🎯 Purpose
This folder contains the gateway guardrails. It checks JWT tokens, applies RBAC, and ensures only the correct frontend role can reach each public endpoint.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Token validation, role checks, tracing, and request guards.
- **❌ Forbidden:** Business logic and any direct data mutation beyond auth/authorization decisions.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** The HTTP pipeline before route handlers run.
- **⬇️ Calls Down To:** Authentication helpers and the routing layer when a request passes validation.

## 📄 Key Components
- `README.md`: Role checks and request gates used by the public API.
