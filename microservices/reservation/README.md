# 🛠️ reservation

## 🎯 Purpose
Reservation lifecycle, conflict prevention, and reservation state. This service owns its own schema, migrations, and event behavior, so the team can change it without touching other domains.

## 🚀 How to Use This Directory
- Work inside this service only when the feature belongs to its domain boundary.
- Keep its API, use cases, domain, and infrastructure separate from other services.

## 📄 Key Files/Subfolders
- `app/`: Clean Architecture implementation.
- `migrations/`: Service-level schema changes.
- `tests/`: Service test suite.
