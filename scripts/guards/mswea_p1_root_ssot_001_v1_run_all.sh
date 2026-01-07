#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
DOC="${ROOT}/docs/mswea/contracts/mswea_core_code_root_ssot_v1.md"

if [[ ! -f "${DOC}" ]]; then
  echo "FAIL: missing core root SSOT"
  exit 1
fi

required=(
  "mswea_core_root: tools/mswea/mswea_core"
  "tests_root: tools/mswea/tests"
  "adapters_root: tools/mswea/mswea_core/adapters"
  "artifacts_root: artifacts/mswea/tasks"
  "Phase 1+ code MUST live under tools/mswea"
  "No Schema Drift"
  "Guard naming: scripts/guards/mswea_p1_"
)

for h in "${required[@]}"; do
  if ! rg -n -F "${h}" "${DOC}" >/dev/null; then
    echo "FAIL: missing '${h}'"
    exit 1
  fi
done

echo "PASS"
