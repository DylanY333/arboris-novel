#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(git rev-parse --show-toplevel)"
if [[ "$PWD" != "$ROOT_DIR" ]]; then
  echo "FAIL: run from repo root: $ROOT_DIR" >&2
  exit 1
fi

COMPOSE_FILE="deploy/docker-compose.yml"
FORCE_BUILD=0

if [[ "${1:-}" == "--build" ]]; then
  FORCE_BUILD=1
elif [[ $# -gt 0 ]]; then
  echo "FAIL: unsupported argument: $1" >&2
  echo "USAGE: bash scripts/dev/run_docker_mysql_stack_v1.sh [--build]" >&2
  exit 1
fi

if [[ ! -f "${ROOT_DIR}/${COMPOSE_FILE}" ]]; then
  echo "FAIL: missing compose file: ${ROOT_DIR}/${COMPOSE_FILE}" >&2
  exit 1
fi

echo "MODE=docker_mysql"
echo "COMPOSE_FILE=${COMPOSE_FILE}"
if [[ "$FORCE_BUILD" == 1 ]]; then
  echo "BUILD_MODE=force_rebuild"
  docker compose -f "${COMPOSE_FILE}" up -d --build db app
else
  echo "BUILD_MODE=reuse_existing_images"
  docker compose -f "${COMPOSE_FILE}" up -d db app
fi

docker compose -f "${COMPOSE_FILE}" ps

echo "=== WAIT: db healthy (timeout 60s) ==="
deadline=$((SECONDS + 60))
db_healthy=0
while [[ "$SECONDS" -lt "$deadline" ]]; do
  if docker compose -f "${COMPOSE_FILE}" ps db --format json 2>/dev/null \
    | rg -n '"Health":"healthy"' >/dev/null; then
    echo "OK: db healthy"
    db_healthy=1
    break
  fi

  if docker compose -f "${COMPOSE_FILE}" ps db 2>/dev/null \
    | rg -n "healthy" >/dev/null; then
    echo "OK: db healthy"
    db_healthy=1
    break
  fi

  sleep 2
done

if [[ "$db_healthy" != 1 ]]; then
  echo "FAIL: db not healthy after 60s" >&2
  exit 1
fi

echo "=== WAIT: app healthy (timeout 90s) ==="
app_deadline=$((SECONDS + 90))
app_healthy=0
while [[ "$SECONDS" -lt "$app_deadline" ]]; do
  if docker compose -f "${COMPOSE_FILE}" ps app --format json 2>/dev/null \
    | rg -n '"Health":"healthy"' >/dev/null; then
    echo "OK: app healthy"
    app_healthy=1
    break
  fi

  if docker compose -f "${COMPOSE_FILE}" ps app 2>/dev/null \
    | rg -n "healthy" >/dev/null; then
    echo "OK: app healthy"
    app_healthy=1
    break
  fi

  sleep 2
done

if [[ "$app_healthy" != 1 ]]; then
  echo "FAIL: app not healthy after 90s" >&2
  exit 1
fi
