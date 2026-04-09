#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${ROOT}"

RUNBOOK_MAIN="scripts/runbooks/w3_trunk_entrypoint_v1.sh"
RUNBOOK_VERIFY="scripts/runbooks/w3_mac_b_done_sealed_verify_v1.sh"
SSOT="docs/mswea/contracts/w3_trunk_entrypoint_ssot_v1.md"

[[ -x "${RUNBOOK_MAIN}" ]] || { echo "RESULT=FAIL reason=missing_main_runbook"; exit 1; }
[[ -x "${RUNBOOK_VERIFY}" ]] || { echo "RESULT=FAIL reason=missing_verify_runbook"; exit 1; }
[[ -s "${SSOT}" ]] || { echo "RESULT=FAIL reason=missing_ssot"; exit 1; }

TASK_ID="${TASK_ID:-W3-AUTO-CODE-DEMO-GO-006}"
out="$(W3_TRUNK_DRY_RUN=1 W3_ENABLE_MAC_B_SCP=0 W3_ENABLE_MAC_B_VERIFY=0 TASK_ID="${TASK_ID}" bash "${RUNBOOK_MAIN}" 2>&1 || true)"
echo "${out}"

echo "${out}" | grep -q "^TRUNK_TASK_ID=${TASK_ID}$" || { echo "RESULT=FAIL reason=missing_trunk_task_id"; exit 1; }
echo "${out}" | grep -q "^TRUNK_L2B_DIR=" || { echo "RESULT=FAIL reason=missing_trunk_l2b_dir"; exit 1; }
echo "${out}" | grep -q "^RESULT=PASS w3_wf_019_trunk_entrypoint_done=true$" || { echo "RESULT=FAIL reason=trunk_dry_run_failed"; exit 1; }

echo "RESULT=PASS"
