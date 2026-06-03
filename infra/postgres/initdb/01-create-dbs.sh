#!/bin/sh
set -e

if [ -z "$POSTGRES_MULTIPLE_DATABASES" ]; then
  echo "No POSTGRES_MULTIPLE_DATABASES specified; skipping additional DB creation."
  exit 0
fi

echo "Creating databases: $POSTGRES_MULTIPLE_DATABASES"

IFS=","
for db in $POSTGRES_MULTIPLE_DATABASES; do
  db=$(echo "$db" | xargs)
  if [ -z "$db" ]; then
    continue
  fi

  echo "Ensuring database exists: $db"
  psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "postgres" <<-EOSQL
    SELECT 'CREATE DATABASE "' || '$db' || '"'
    WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '$db')\gexec
EOSQL

done
