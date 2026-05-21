# 📁 app

## 🎯 Purpose
This is the gateway composition root. It wires the public API pipeline, connects middleware, and assembles the routing layer that fronts every EV Charging SaaS request.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Request composition, dependency wiring, middleware setup, and service-client integration.
- **❌ Forbidden:** Domain business logic, database access, and service-specific persistence concerns.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** `gateway/main.py` at process startup.
- **⬇️ Calls Down To:** `api/`, `application/`, and `infrastructure/` layers.

## 📄 Key Components
- `api/`: Public HTTP routes and request validation.
- `middleware/`: JWT and RBAC enforcement.
- `infrastructure/`: Service clients and transport adapters.
