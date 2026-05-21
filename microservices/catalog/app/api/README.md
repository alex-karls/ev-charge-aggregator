# 📁 api

## 🎯 Purpose
This folder is the HTTP boundary for the service. It validates incoming requests, turns them into clean DTOs, and delegates to application use cases.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Route definitions, controllers, and request schemas.
- **❌ Forbidden:** Business rules, repository logic, and raw database access.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** External HTTP requests from the gateway.
- **⬇️ Calls Down To:** `application/use_cases/` and service DTO mappers.

## 📄 Key Components
- `routes.py`: API route registration.
- `controllers/`: Thin request handlers.
- `schemas/`: Request and response validation shapes.
