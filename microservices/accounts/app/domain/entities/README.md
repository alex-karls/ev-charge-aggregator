# 📁 entities

## 🎯 Purpose
Domain entities such as User and role identifiers that enforce identity invariants.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Core entities and aggregates that enforce invariants.
- **❌ Forbidden:** Database or framework imports.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** `application/use_cases/`.
- **⬇️ Calls Down To:** Other domain objects and repository-backed persistence models.

## 📄 Key Components
- `README.md`: Entity boundary contract.
