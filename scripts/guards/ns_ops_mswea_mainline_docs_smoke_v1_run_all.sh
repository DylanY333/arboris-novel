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

blocked() {
  echo "MAINLINE_DOCS_STATUS=BLOCKED"
  echo "${POLICY_KEY}=BLOCKED"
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

gate_output="$(python3 - <<'PY'
from tools.mswea.mswea_core.roadmap.dag_gate_v1 import gate_task_from_files

result = gate_task_from_files(".", "NS-OPS-MSWEA-INT-002")
missing = ",".join(result.get("missing_deps", []))
print(f"RESULT={result.get('result')}")
print(f"REASON={result.get('reason')}")
print(f"MISSING_DEPS={missing}")
PY
)"

gate_result="$(printf "%s\n" "${gate_output}" | rg -n '^RESULT=' | tail -n1 | sed 's/^RESULT=//')"
if [ "${gate_result}" = "BLOCKED" ]; then
  echo "DAG_STATUS=LOCKED"
  missing="$(printf "%s\n" "${gate_output}" | rg -n '^MISSING_DEPS=' | tail -n1 | sed 's/^MISSING_DEPS=//')"
  echo "MISSING_DEPENDENCIES=[${missing}]"
  blocked
fi

if [ ! -f "${DOC_PATH}" ]; then
  fail
fi

rg -nF "Default Executor: MSWEA" "${DOC_PATH}" >/dev/null || fail
rg -nF "Branch: task/next" "${DOC_PATH}" >/dev/null || fail
rg -nF "Evidence: runner artifacts only" "${DOC_PATH}" >/dev/null || fail
rg -nF "Forbidden: tools/mini-swe-agent" "${DOC_PATH}" >/dev/null || fail

pass
