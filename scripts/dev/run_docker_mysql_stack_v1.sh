#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(git rev-parse --show-toplevel)"
if [[ "$PWD" != "$ROOT_DIR" ]]; then
  echo "FAIL: run from repo root: $ROOT_DIR" >&2
  exit 1
fi

COMPOSE_FILE="deploy/docker-compose.yml"
PROFILE="mysql"

if [[ ! -f "${ROOT_DIR}/${COMPOSE_FILE}" ]]; then
  echo "FAIL: missing compose file: ${ROOT_DIR}/${COMPOSE_FILE}" >&2
  exit 1
fi

echo "MODE=docker_mysql"
echo "COMPOSE_FILE=${COMPOSE_FILE}"
echo "PROFILE=${PROFILE}"

docker compose -f "${COMPOSE_FILE}" --profile "${PROFILE}" up -d --build db app
docker compose -f "${COMPOSE_FILE}" --profile "${PROFILE}" ps

echo "=== WAIT: db healthy (timeout 60s) ==="
deadline=$((SECONDS + 60))
while [[ "$SECONDS" -lt "$deadline" ]]; do
  if docker compose -f "${COMPOSE_FILE}" --profile "${PROFILE}" ps db --format json 2>/dev/null \
    | rg -n '"Health":"healthy"' >/dev/null; then
    echo "OK: db healthy"
    exit 0
  fi

  if docker compose -f "${COMPOSE_FILE}" --profile "${PROFILE}" ps db 2>/dev/null \
    | rg -n "healthy" >/dev/null; then
    echo "OK: db healthy"
    exit 0
  fi

  sleep 2
done

echo "FAIL: db not healthy after 60s" >&2
exit 1
