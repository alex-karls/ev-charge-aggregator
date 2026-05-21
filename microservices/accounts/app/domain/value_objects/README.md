# 📁 value_objects

## 🎯 Purpose
Email, ProviderId, RoleId, and EndpointUrl value objects.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Immutable values like IDs, coordinates, money, and time windows.
- **❌ Forbidden:** Primitive leakage and framework behavior.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** Entities and use cases that need validated values.
- **⬇️ Calls Down To:** Domain entities, services, and schemas.

## 📄 Key Components
- `README.md`: Value object boundary rules.
