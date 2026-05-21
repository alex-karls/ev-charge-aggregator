# 📁 consumer

## 🎯 Purpose
This folder contains the consumer reservation overlay and end-user screens. It exists to let authenticated EV drivers browse charging points, inspect availability, and create reservations without leaving the single SPA.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Consumer reservation views, booking overlays, trip/history widgets, and gateway API clients for user-facing data.
- **❌ Forbidden:** Provider/admin logic, cross-domain imports, and direct calls to internal services or databases.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** The SPA wrapper when the JWT indicates the consumer role.
- **⬇️ Calls Down To:** Shared components, the map component, and gateway endpoints for catalog/reservation data.

## 📄 Key Components
- `README.md`: Consumer module contract and its data responsibilities.
