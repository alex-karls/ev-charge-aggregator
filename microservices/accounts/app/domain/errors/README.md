# 📁 errors

## 🎯 Purpose
Identity and registry failures such as duplicate email, invalid provider spec, or unsupported role state.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Business rule violations and domain-specific failures.
- **❌ Forbidden:** Framework-specific exceptions or transport concerns.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** `application/use_cases/`.
- **⬇️ Calls Down To:** Entities and domain services that raise them.

## 📄 Key Components
- `README.md`: Domain error contract.
