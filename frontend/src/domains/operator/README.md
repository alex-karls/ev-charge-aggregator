# 📁 operator

## 🎯 Purpose
This folder contains the internal operator tools used by staff to control the platform. It covers network registration, provider approvals, compliance views, and operational oversight for the EV charging network.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Admin screens, provider onboarding flows, audit views, and gateway calls restricted by operator RBAC.
- **❌ Forbidden:** Consumer/provider UI logic, direct service access, and any local business rules unrelated to admin workflows.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** The SPA wrapper when the JWT indicates the operator role.
- **⬇️ Calls Down To:** Shared UI components and gateway endpoints that expose internal admin data.

## 📄 Key Components
- `README.md`: Operator-only controls and boundary rules for internal tooling.
