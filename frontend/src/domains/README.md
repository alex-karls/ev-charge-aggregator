# 📁 domains

## 🎯 Purpose
This is the isolation boundary for role-based user panels in the single SPA. It keeps consumer, provider, and operator UX modules separate so they can evolve independently and be split out later if needed.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Role-specific React views, route segments, dashboard widgets, and local UI state.
- **❌ Forbidden:** Cross-domain imports, direct microservice calls, and shared authentication logic outside the shell.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** The SPA shell after decoding the JWT role claims.
- **⬇️ Calls Down To:** `components/` for shared UI and the gateway for all data access.

## 📄 Key Components
- `consumer/`: End-user reservation and map overlay screens.
- `provider/`: Provider statistics and station management dashboards.
- `operator/`: Internal admin and network registration tools.
