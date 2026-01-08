#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

TASK_ID="NS-OPS-MSWEA-INT-002"
POLICY_KEY="POLICY_NS_OPS_MSWEA_MAINLINE_DOCS_SMOKE_V1"
DOC_PATH="docs/mswea/consumption/novel_system_mainline_executor_note_v1.md"

pass() {
  echo "${POLICY_KEY}=PASS"
  echo "exit=0"
  exit 0
}

fail() {
  echo "${POLICY_KEY}=FAIL"
  echo "exit=1"
  exit 1
}

echo "TASK_ID=${TASK_ID}"

./scripts/guards/mswea_workspace_roots_guard_v1_run_all.sh
./scripts/guards/mswea_legacy_boundary_guard_v1_run_all.sh

if [ ! -f "${DOC_PATH}" ]; then
  fail
fi

rg -nF "Default Executor: MSWEA" "${DOC_PATH}" >/dev/null || fail
rg -nF "Branch: task/next" "${DOC_PATH}" >/dev/null || fail
rg -nF "Evidence: runner artifacts only" "${DOC_PATH}" >/dev/null || fail
rg -nF "Forbidden: tools/mini-swe-agent" "${DOC_PATH}" >/dev/null || fail

pass
