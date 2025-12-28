#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(git rev-parse --show-toplevel)"
if [[ "$PWD" != "$ROOT_DIR" ]]; then
  echo "FAIL: run from repo root: $ROOT_DIR" >&2
  exit 1
fi

ENV_FILE="${ROOT_DIR}/.env"
if [[ ! -f "$ENV_FILE" ]]; then
  echo "FAIL: missing .env at repo root: $ENV_FILE" >&2
  exit 1
fi

VENV_ACTIVATE="${ROOT_DIR}/backend/.venv/bin/activate"
if [[ ! -f "$VENV_ACTIVATE" ]]; then
  echo "FAIL: missing venv activate: $VENV_ACTIVATE" >&2
  echo "hint: cd backend && python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt" >&2
  exit 1
fi

source "$VENV_ACTIVATE"

export $(grep -v '^#' "$ENV_FILE" | xargs)
export DB_PROVIDER="sqlite"
export DATABASE_URL="sqlite+aiosqlite:///backend/storage/arboris.db"

echo "MODE=sqlite_local"
echo "DB_PROVIDER=${DB_PROVIDER}"
echo "DATABASE_URL=${DATABASE_URL}"

cd "${ROOT_DIR}/backend"
exec uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
