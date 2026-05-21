# 📁 services

## 🎯 Purpose
Conflict detection and confirm/expire policy that spans reservation, point, and provider state.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Cross-entity business rules.
- **❌ Forbidden:** Transport, persistence, and framework-specific code.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** `application/use_cases/`.
- **⬇️ Calls Down To:** Entities, value objects, and error types.

## 📄 Key Components
- `README.md`: Domain service contract.
