#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

echo "=== NS-GOV-GX-PREFLIGHT-v1 | RUN_ALL (script-only evidence) ==="
echo "root=$ROOT"

echo
echo "=== EVD-0 workspace status (porcelain) ==="
git status --porcelain

echo
echo "=== EVD-0 scope guard (tracked+untracked, file-level, ignore caches) ==="
source scripts/gates/_lib_gate_v1.sh

ALLOWED=(
  "openspec/specs/system/pytest_addopts_policy_v1.md"
  "scripts/gates/gx_05_pytest_pollution_v1.sh"
  "scripts/guards/mswea_gov_preflight_entry_v1_run_all.sh"
  "scripts/guards/ns_gov_gx_preflight_v1_run_all.sh"
)

scope_guard_allow_exact "${ALLOWED[@]}" || exit 1

echo
echo "=== EVD-1 SSOT token check ==="
rg -n '^ALLOW_PYTEST_INI_ADDOPTS:[[:space:]]*YES[[:space:]]*$' \
  openspec/specs/system/pytest_addopts_policy_v1.md >/dev/null
echo "OK: SSOT allows pytest.ini addopts"

echo
echo "=== EVD-2 gx_detect (allow non-main for branch validation) ==="
GX_ALLOW_NON_MAIN=1 bash scripts/gates/gx_detect_v1.sh
echo "OK: gx_detect completed"

echo
echo "PASS"
exit 0
