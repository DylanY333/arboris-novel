#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$REPO_ROOT"

echo "[ns_openclaw_writingdesk_e2e_smoke] repo_root=$REPO_ROOT"
echo "[ns_openclaw_writingdesk_e2e_smoke] git_status_start"
git status --porcelain || true

# Required artifacts for OpenClaw assistant + hook flow.
for p in \
  backend/tests/openclaw/test_assistant_gateway_api_v1.py \
  backend/tests/hooks/test_hook_chain_ledger_v2.py \
  backend/app/api/routers/openclaw_assistant.py \
  backend/app/services/openclaw_assistant_service.py \
  backend/app/services/hook_chain_ledger_service_v2.py \
  docs/prd/openclaw/PRD_v1.md
  do
  if [[ ! -f "$p" ]]; then
    echo "[FAIL] missing required file: $p"
    exit 1
  fi
  done

# Policy token checks for guarded mode.
grep -nE "tool_whitelist|fail_closed|breaker" docs/prd/openclaw/PRD_v1.md >/dev/null

# Backend OpenClaw/hook smoke.
backend/.venv/bin/python -m pytest -q -o addopts= \
  backend/tests/openclaw/test_assistant_gateway_api_v1.py \
  backend/tests/hooks/test_hook_chain_ledger_v2.py

# WritingDesk frontend smoke (unit + type safety) in non-interactive shell.
export PATH="$HOME/.nvm/versions/node/v22.16.0/bin:$HOME/.nvm/versions/node/v24.11.1/bin:/usr/local/bin:/opt/homebrew/bin:$PATH"
if ! command -v npm >/dev/null 2>&1; then
  echo "[FAIL] npm not found in PATH"
  exit 1
fi
npm --prefix frontend run test:unit
npm --prefix frontend run type-check

echo "RESULT=PASS"
