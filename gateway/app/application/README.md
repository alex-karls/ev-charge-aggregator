# 📁 application

## 🎯 Purpose
This folder orchestrates gateway-side request composition when one frontend call needs data from more than one service. It keeps the gateway thin while still letting it aggregate responses for the SPA.

## ⚖️ Architecture Rules & Boundaries
- **✅ Allowed:** Read-only orchestration, API composition, and DTO assembly for multi-service responses.
- **❌ Forbidden:** Business rules owned by services, database access, and transport-specific controller logic.

## 🔄 Interactions & Data Flow
- **⬇️ Called By:** Gateway route handlers and controller adapters.
- **⬇️ Calls Down To:** Service clients in `infrastructure/` and response mappers.

## 📄 Key Components
- `README.md`: Composition logic used when the SPA needs merged data.
