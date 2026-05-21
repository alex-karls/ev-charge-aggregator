# 📁 infrastructure

## 🎯 Purpose
Technical adapters for persistence, messaging, and external systems.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Database adapters, messaging adapters, and service-specific integrations.
- **❌ Forbidden:** Business rules and domain decisions.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** Application use cases and event consumers.
- **⬇️ Calls Down To:** `db/`, `messaging/`, and service-specific adapters.

## 📄 Key Components
- `db/`: Database models and repositories.
- `messaging/`: Event bus integration.
