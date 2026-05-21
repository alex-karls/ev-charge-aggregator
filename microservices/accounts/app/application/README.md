# 📁 application

## 🎯 Purpose
Use-case orchestration for the service. It coordinates domain entities, repositories, and external adapters without knowing transport details.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Business workflows that span multiple domain objects or repositories.
- **❌ Forbidden:** HTTP, ORM, and broker implementation details.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** Controllers and route handlers.
- **⬇️ Calls Down To:** `domain/`, `infrastructure/db/repositories/`, and messaging adapters.

## 📄 Key Components
- `use_cases/`: Concrete business workflows for the service.
