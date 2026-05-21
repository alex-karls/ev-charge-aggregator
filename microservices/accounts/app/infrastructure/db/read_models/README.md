# 🛠️ read_models

## 🎯 Purpose
Read-only cache tables synced from broker events, such as RabbitMQ-delivered updates from other services.

## 🚀 How to Use This Directory
- Use these tables for local lookups and cross-service views only.
- Never mutate them from write use cases; refresh them from event consumers.

## 📄 Key Files/Subfolders
- `README.md`: Read-model sync rules and cache behavior.
