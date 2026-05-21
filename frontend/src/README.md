# 📁 src

## 🎯 Purpose
This is the SPA source root for the EV Charging platform. It wires the role-aware shell, shared UI components, and domain modules into one deployable frontend that only talks to the API gateway.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** React components, routing, token decoding, UI state, and gateway API clients.
- **❌ Forbidden:** Direct calls to microservices, database access, and cross-domain imports that bypass the shell.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** `frontend/src/main.tsx` and the SPA bootstrap entry.
- **⬇️ Calls Down To:** `components/` for shared UI and `domains/` for role-specific panels.

## 📄 Key Components
- `components/`: Shared UI primitives and the authoritative map component.
- `domains/`: Consumer, provider, and operator modules mounted by JWT role.
