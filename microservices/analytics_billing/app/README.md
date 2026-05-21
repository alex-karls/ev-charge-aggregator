# 📁 app

## 🎯 Purpose
Service composition root for Clean Architecture layers. It wires the HTTP API, application use cases, domain model, repositories, and infrastructure adapters into one process.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Runtime wiring, application bootstrap, and layer composition.
- **❌ Forbidden:** Business rules, transport code mixed into the domain, and direct database access from the wrong layer.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** `services/analytics_billing/main.py` at service startup.
- **⬇️ Calls Down To:** `api/`, `application/`, `domain/`, and `infrastructure/`.

## 📄 Key Components
- `api/`: HTTP boundary.
- `application/`: Use-case orchestration.
- `domain/`: Pure business model.
- `infrastructure/`: Persistence and integrations.
