#!/usr/bin/env bash
# Creates .env files from the example templates and optionally seeds the admin operator.
# Run from the repo root: bash scripts/setup-env.sh
# Seed admin after docker is up: bash scripts/setup-env.sh --seed-admin

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

SEED_ADMIN=false
ADMIN_EMAIL="admin@saasplug.com"
ADMIN_PASSWORD="Admin1234!Admin"
ADMIN_NAME="Admin"

for arg in "$@"; do
  case $arg in
    --seed-admin) SEED_ADMIN=true ;;
    --email=*)    ADMIN_EMAIL="${arg#*=}" ;;
    --password=*) ADMIN_PASSWORD="${arg#*=}" ;;
    --name=*)     ADMIN_NAME="${arg#*=}" ;;
  esac
done

copy_env() {
  local src="$1"
  local dst="$2"
  local label="$3"

  if [ -f "$dst" ]; then
    echo "[skip] $label already exists at $dst"
  else
    cp "$src" "$dst"
    echo "[ok]   Created $dst from $src"
  fi
}

read_env_var() {
  local file="$1"
  local key="$2"
  grep -E "^${key}=" "$file" | head -1 | cut -d'=' -f2-
}

copy_env "$ROOT_DIR/env.example"           "$ROOT_DIR/.env"          "Root .env"
copy_env "$ROOT_DIR/frontend/.env.example" "$ROOT_DIR/frontend/.env" "Frontend .env"

echo ""
echo "Done. Edit the files above and replace every 'change-me-*' value before starting Docker Compose."

if [ "$SEED_ADMIN" = false ]; then exit 0; fi

echo ""
echo "Seeding admin operator..."

ENV_FILE="$ROOT_DIR/.env"
PORT=$(read_env_var "$ENV_FILE" "ACCOUNTS_HOST_PORT")
SECRET=$(read_env_var "$ENV_FILE" "ACCOUNTS_OPERATOR_SIGNUP_SECRET")

PORT="${PORT:-5522}"
if [ -z "$SECRET" ]; then
  echo "[error] ACCOUNTS_OPERATOR_SIGNUP_SECRET not found in .env"
  exit 1
fi

echo "  Waiting for accounts service on port $PORT..."
for i in $(seq 1 30); do
  if curl -sf "http://localhost:${PORT}/health" > /dev/null 2>&1; then
    break
  fi
  if [ "$i" -eq 30 ]; then
    echo "[error] Accounts service did not become ready. Is Docker running?"
    exit 1
  fi
  sleep 2
done

HTTP_STATUS=$(curl -s -o /tmp/seed_response.json -w "%{http_code}" \
  -X POST "http://localhost:${PORT}/operators/signup" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"${ADMIN_EMAIL}\",\"password\":\"${ADMIN_PASSWORD}\",\"full_name\":\"${ADMIN_NAME}\",\"signup_secret\":\"${SECRET}\"}")

if [ "$HTTP_STATUS" = "201" ]; then
  echo "[ok]   Admin operator created: $ADMIN_EMAIL"
elif [ "$HTTP_STATUS" = "409" ]; then
  echo "[skip] Admin operator already exists: $ADMIN_EMAIL"
else
  echo "[error] Failed to create admin (HTTP $HTTP_STATUS):"
  cat /tmp/seed_response.json
  exit 1
fi
