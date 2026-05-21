# 📁 components

## 🎯 Purpose
Shared UI primitives, layout wrappers, and page scaffolding live here so every frontend domain renders with the same shell and interaction model.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Reusable React UI, layouts, navigation shells, shared map overlays, and presentation-only helpers.
- **❌ Forbidden:** Feature-specific business logic, service calls, and role-specific state that belongs in a domain module.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** `frontend/src/domains/*` and the SPA shell.
- **⬇️ Calls Down To:** `map/` and any small presentational subcomponents.

## 📄 Key Components
- `map/`: Single authoritative map component used across map browsing and overlays.
