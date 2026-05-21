# 📁 provider

## 🎯 Purpose
This folder contains the provider-facing management dashboard. It serves EV charging network operators with station status, utilization analytics, pricing-related views, and management workflows for the stations they own.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Provider dashboards, station management views, utilization charts, and read-only gateway calls for provider-owned data.
- **❌ Forbidden:** Consumer reservation flows, operator-only tooling, and direct access to microservice internals.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** The SPA wrapper when the JWT indicates the provider role.
- **⬇️ Calls Down To:** Shared UI components and gateway endpoints that expose provider-specific API responses.

## 📄 Key Components
- `README.md`: Provider dashboard expectations and the data it can access.
