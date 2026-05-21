# 📁 map

## 🎯 Purpose
This folder holds the single authoritative public map component for charging-point discovery. It is responsible for rendering point markers, statuses, and search/filter overlays that the consumer experience depends on.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Map UI, marker rendering, filter UI, status badges, and interactions that emit UI events.
- **❌ Forbidden:** Direct data fetching from internal services and any domain-specific reservation or provider logic.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** Consumer-facing views and shared page layouts.
- **⬇️ Calls Down To:** Browser-only map libraries and shared presentation utilities.

## 📄 Key Components
- `README.md`: Documents the only map component that should be reused across the SPA.
