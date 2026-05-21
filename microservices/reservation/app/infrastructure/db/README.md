# 🛠️ db

## 🎯 Purpose
Database boundary split into write models, read models, and repositories.

## 🚀 How to Use This Directory
- Put source-of-truth tables in `write_models/` and synced projections in `read_models/`.
- Keep all persistence access behind repositories.

## 📄 Key Files/Subfolders
- `write_models/`: Authoritative service-owned tables.
- `read_models/`: Read-only projections synced from broker events.
- `repositories/`: Persistence abstraction layer.
