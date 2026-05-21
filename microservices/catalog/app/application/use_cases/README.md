# 📁 use_cases

## 🎯 Purpose
Concrete application workflows for one meaningful business action at a time.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Orchestrated use cases that apply domain rules and persist through repositories.
- **❌ Forbidden:** Transport code and direct ORM or broker details.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** `app/api/controllers/` or broker consumers.
- **⬇️ Calls Down To:** `domain/` and `infrastructure/db/repositories/`.

## 📄 Key Components
- `README.md`: Use-case orchestration notes.
