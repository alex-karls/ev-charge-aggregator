# 🛠️ gateway

## 🎯 Purpose
Public API gateway and reverse proxy layer for the entire EV Charging platform.

## 🚀 How to Use This Directory
- Use this folder to expose the browser-facing API and enforce auth at the edge.
- Keep the frontend isolated from direct service topology.
- Run locally through Docker Compose at `http://localhost:8080`.
- See `ROUTE_MAP.md` for public paths, auth policy, and upstream targets.

## 📄 Key Files/Subfolders
- `main.py`: Gateway process entrypoint.
- `app/`: Routing, middleware, and orchestration.
- `tests/`: Edge-level tests for auth and routing.
