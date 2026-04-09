#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(git rev-parse --show-toplevel)"
if [[ "$PWD" != "$ROOT_DIR" ]]; then
  echo "FAIL: run from repo root: $ROOT_DIR" >&2
  exit 1
fi

ENV_FILE="${ROOT_DIR}/.env"
ENV_EXAMPLE="${ROOT_DIR}/deploy/.env.example"
FRONTEND_DIR="${ROOT_DIR}/frontend"
STACK_SCRIPT="${ROOT_DIR}/scripts/dev/run_docker_mysql_stack_v1.sh"
FORCE_FRONTEND_BUILD=0
NPM_ONLINE_FLAGS=(
  --prefer-offline
  --no-audit
  --no-fund
  --fetch-retries=2
  --fetch-retry-mintimeout=2000
  --fetch-retry-maxtimeout=10000
)

if [[ "${1:-}" == "--rebuild-frontend" ]]; then
  FORCE_FRONTEND_BUILD=1
elif [[ $# -gt 0 ]]; then
  echo "FAIL: unsupported argument: $1" >&2
  echo "USAGE: bash scripts/dev/run_quickstart_v1.sh [--rebuild-frontend]" >&2
  exit 1
fi

for required in "$FRONTEND_DIR/package.json" "$STACK_SCRIPT" "$ENV_EXAMPLE"; do
  if [[ ! -e "$required" ]]; then
    echo "FAIL: missing required path: $required" >&2
    exit 1
  fi
done

if [[ ! -f "$ENV_FILE" ]]; then
  cp "$ENV_EXAMPLE" "$ENV_FILE"
  echo "INIT: copied deploy/.env.example -> .env"
fi

warn_placeholder() {
  local pattern="$1"
  local label="$2"
  if rg -n "^${pattern}$" "$ENV_FILE" >/dev/null 2>&1; then
    echo "WARN: ${label} still looks like a placeholder in .env" >&2
  fi
}

warn_placeholder "SECRET_KEY=your-secret-key-change-me-to-random-string" "SECRET_KEY"
warn_placeholder "OPENAI_API_KEY=sk-your-api-key-here" "OPENAI_API_KEY"
warn_placeholder "MYSQL_PASSWORD=your-database-password-change-me" "MYSQL_PASSWORD"
warn_placeholder "MYSQL_ROOT_PASSWORD=your-root-password-change-me" "MYSQL_ROOT_PASSWORD"
warn_placeholder "OPENAI_MODEL_NAME=your-model-here" "OPENAI_MODEL_NAME"

if ! command -v npm >/dev/null 2>&1; then
  echo "FAIL: npm is required for frontend build" >&2
  exit 1
fi

if ! command -v docker >/dev/null 2>&1; then
  echo "FAIL: docker is required for docker quickstart" >&2
  exit 1
fi

frontend_deps_healthy() {
  [[ -d node_modules ]] || return 1

  if find node_modules -maxdepth 1 -type d -name '.*-*' ! -name '.bin' | grep -q .; then
    return 1
  fi

  local required_bins=(
    "node_modules/.bin/run-p"
    "node_modules/.bin/vite"
    "node_modules/.bin/vue-tsc"
  )
  local required_bin
  for required_bin in "${required_bins[@]}"; do
    [[ -x "$required_bin" ]] || return 1
  done

  node --input-type=module -e 'await import("vite"); await import("rollup/parseAst")' >/dev/null 2>&1
}

frontend_build_required() {
  [[ "$FORCE_FRONTEND_BUILD" == "1" ]] && return 0
  [[ ! -f dist/index.html ]] && return 0

  return 1
}

echo "STEP=frontend_prepare"
(
  cd "$FRONTEND_DIR"
  if frontend_build_required; then
    echo "STEP=frontend_build_required"
    echo "STEP=frontend_install"
    if [[ -f package-lock.json ]]; then
      if frontend_deps_healthy; then
        echo "STEP=frontend_install_skipped_cached"
      else
        echo "STEP=frontend_repair_dependencies"
        echo "INFO=frontend dependency tree is missing build binaries or has interrupted temp dirs"
        echo "INFO=trying offline cache restore first; if cache is incomplete, quickstart falls back to bounded online npm ci"
        rm -rf node_modules
        if npm ci --offline --no-audit --no-fund; then
          echo "STEP=frontend_repair_completed_offline"
        else
          echo "STEP=frontend_offline_cache_miss_fallback_online"
          rm -rf node_modules
          npm ci "${NPM_ONLINE_FLAGS[@]}"
        fi
      fi
    else
      npm install "${NPM_ONLINE_FLAGS[@]}"
    fi

    echo "STEP=frontend_build"
    npm run build
  else
    echo "STEP=frontend_build_skipped_existing_dist"
    echo "INFO=using existing frontend/dist for fast startup; pass --rebuild-frontend to rebuild static assets"
  fi
)

echo "STEP=docker_mysql_stack"
bash "$STACK_SCRIPT"

APP_PORT="$(
  awk -F= '
    $1 == "APP_PORT" {
      gsub(/^[ \t]+|[ \t]+$/, "", $2)
      print $2
      found=1
      exit
    }
    END {
      if (!found) print "1216"
    }
  ' "$ENV_FILE"
)"

echo "READY=http://localhost:${APP_PORT}"
