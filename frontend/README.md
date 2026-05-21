# 🛠️ frontend

## 🎯 Purpose
Single SPA for the EV Charging product with strict role-based domain isolation inside `src/`.

## 🚀 How to Use This Directory
- Use this folder for all frontend work and keep it as one deployable application.
- The SPA should call the gateway only, never internal services directly.

## 📄 Key Files/Subfolders
- `package.json`: Frontend scripts and dependencies.
- `Dockerfile`: Container build for the SPA.
- `src/`: SPA source root.
