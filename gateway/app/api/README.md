# 📁 api

## 🎯 Purpose
This folder is the public HTTP transport layer of the gateway. It defines the routes that the frontend is allowed to call and shapes those requests before any internal service sees them.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** FastAPI routes, request/response validation, mapping to DTOs, and response shaping.
- **❌ Forbidden:** Business logic, direct database access, and service-specific rules that belong in microservices.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** External browser requests from the SPA.
- **⬇️ Calls Down To:** `middleware/` for auth and `application/` or service clients for aggregation.

## 📄 Key Components
- `routes.py`: Public route declarations for the EV platform.
- `controllers/`: Thin request handlers.
- `schemas/`: Payload validation for gateway contracts.
