# 🛠️ gateway

## 🎯 Purpose
Public API gateway and reverse proxy layer for the entire EV Charging platform.

## 🚀 How to Use This Directory
- Use this folder to expose the browser-facing API and enforce auth at the edge.
- Keep the frontend isolated from direct service topology.

## 📄 Key Files/Subfolders
- `main.py`: Gateway process entrypoint.
- `app/`: Routing, middleware, and orchestration.
- `tests/`: Edge-level tests for auth and routing.
