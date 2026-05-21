# 📁 domain

## 🎯 Purpose
Pure business core with no framework or database imports. It defines the EV-specific rules, invariants, and language of the service.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Business rules, invariants, entities, value objects, domain events, and domain services.
- **❌ Forbidden:** HTTP code, ORM classes, database drivers, and any framework dependency.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** Use cases and test suites.
- **⬇️ Calls Down To:** Entities, value objects, services, errors, and event definitions.

## 📄 Key Components
- `entities/`: Core entities and aggregates.
- `services/`: Cross-entity business rules.
- `errors/`: Business rule violations.
- `events/`: Domain event definitions.
- `value_objects/`: Immutable domain values.
- `enums/`: Stable domain states.
