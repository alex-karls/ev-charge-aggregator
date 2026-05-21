# 🛠️ contracts

## 🎯 Purpose
Cross-service contract boundary for the event bus and auth assumptions.

## 🚀 How to Use This Directory
- Put versioned contracts here when producers and consumers need to agree on payload shape.
- Keep these files backward compatible whenever possible.

## 📄 Key Files/Subfolders
- `events/`: Broker event schemas.
- `auth/`: JWT and RBAC contract notes.
