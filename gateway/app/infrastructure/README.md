# 📁 infrastructure

## 🎯 Purpose
This folder holds the gateway’s technical adapters: downstream service clients, transport helpers, and integration concerns. It isolates how the public edge talks to the microservice layer.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** HTTP clients, caching, logging adapters, and other technical glue.
- **❌ Forbidden:** Gateway business rules, RBAC policy decisions, and domain logic from services.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** Gateway application/orchestration code.
- **⬇️ Calls Down To:** Internal service endpoints, broker-aware helpers, and technical integrations.

## 📄 Key Components
- `README.md`: How the gateway reaches service backends.
