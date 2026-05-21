# 📁 controllers

## 🎯 Purpose
Thin HTTP handlers that map requests to use cases.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Request-to-use-case mapping and response adaptation.
- **❌ Forbidden:** Business logic, persistence, and broker handling.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** `app/api/routes.py` and HTTP dispatch.
- **⬇️ Calls Down To:** `application/use_cases/`.

## 📄 Key Components
- `README.md`: Controller boundary rules.
