# 📁 schemas

## 🎯 Purpose
Request and response validation shapes for the API.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Payload validation and normalization before use cases run.
- **❌ Forbidden:** Business logic and persistence concerns.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** `app/api/routes.py` and controllers.
- **⬇️ Calls Down To:** `application/use_cases/` after data is normalized.

## 📄 Key Components
- `README.md`: Schema boundary notes.
