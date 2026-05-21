# 📁 events

## 🎯 Purpose
provider.update payload intent for downstream sync consumers.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Domain event intent and payload definitions.
- **❌ Forbidden:** Broker transport implementation or queue wiring.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** `application/use_cases/` when a state change emits an event.
- **⬇️ Calls Down To:** Shared event schemas and messaging adapters.

## 📄 Key Components
- `README.md`: Event contract notes.
