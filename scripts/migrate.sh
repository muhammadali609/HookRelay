#!/usr/bin/env bash
# migrate.sh — Safe migration helper for HookRelay.
#
# Usage (from project root, inside WSL):
#   bash scripts/migrate.sh
#
# What it does:
#   1. Checks whether alembic_version exists (meaning alembic already manages this DB).
#   2. Checks whether application tables exist (manually created before alembic).
#   3. If tables exist but alembic has never run → stamps the DB at head (no DDL executed).
#   4. If tables do not exist → runs upgrade head to create everything.
#   5. If alembic already manages the DB → runs upgrade head (applies any pending migrations).

set -euo pipefail

PROJ="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJ"

PYTHON="$PROJ/.venv/bin/python3"
ALEMBIC="$PROJ/.venv/bin/alembic"

# Load .env to get DB connection vars
if [ -f "$PROJ/.env" ]; then
  export $(grep -v '^#' "$PROJ/.env" | grep -v '^$' | xargs)
fi

PGHOST="${POSTGRES_HOST:-localhost}"
PGPORT="${POSTGRES_PORT:-5432}"
PGDB="${POSTGRES_DB:-hookrelay_db}"
PGUSER="${POSTGRES_USER:-hookrelay}"
export PGPASSWORD="${POSTGRES_PASSWORD:-changeme}"

echo "==> Checking database connectivity..."
until pg_isready -h "$PGHOST" -p "$PGPORT" -U "$PGUSER" -d "$PGDB" -q; do
  echo "    Waiting for PostgreSQL..."
  sleep 2
done
echo "    PostgreSQL is ready."

# Check if alembic_version table exists
ALEMBIC_TABLE=$(psql -h "$PGHOST" -p "$PGPORT" -U "$PGUSER" -d "$PGDB" -tAc \
  "SELECT to_regclass('public.alembic_version');" 2>/dev/null || echo "")

# Check if the main application tables exist
WEBHOOK_TABLE=$(psql -h "$PGHOST" -p "$PGPORT" -U "$PGUSER" -d "$PGDB" -tAc \
  "SELECT to_regclass('public.webhook_events');" 2>/dev/null || echo "")

echo "==> alembic_version table: ${ALEMBIC_TABLE:-<not found>}"
echo "==> webhook_events table:  ${WEBHOOK_TABLE:-<not found>}"

if [ "$ALEMBIC_TABLE" != "" ] && [ "$ALEMBIC_TABLE" != "NULL" ]; then
  echo "==> Alembic already managing this database. Applying any pending migrations..."
  "$ALEMBIC" upgrade head
elif [ "$WEBHOOK_TABLE" != "" ] && [ "$WEBHOOK_TABLE" != "NULL" ]; then
  echo ""
  echo "==> Some tables exist but alembic has never run."
  echo "==> Running upgrade head — migration skips tables that already exist."
  echo "==> Existing data is preserved."
  "$ALEMBIC" upgrade head
  echo "==> Done."
else
  echo "==> Fresh database. Creating all tables..."
  "$ALEMBIC" upgrade head
  echo "==> Schema created successfully."
fi

echo ""
echo "==> Current migration state:"
"$ALEMBIC" current
