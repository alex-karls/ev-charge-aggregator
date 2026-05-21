# 📁 errors

## 🎯 Purpose
Sync failures such as provider auth errors, bad payloads, or adapter mapping issues.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Business rule violations and domain-specific failures.
- **❌ Forbidden:** Framework-specific exceptions or transport concerns.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** `application/use_cases/`.
- **⬇️ Calls Down To:** Entities and domain services that raise them.

## 📄 Key Components
- `README.md`: Domain error contract.
