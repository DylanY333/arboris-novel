#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
cd "${ROOT}"

export SYSTEM_ROLE="MAC_A_FACTORY"

required_env=(
  "PLANE_TASKS_PATH"
  "PLANE_SSH_HOST"
  "PLANE_SSH_USER"
  "PLANE_SSH_PORT"
  "PLANE_BASE"
  "PLANE_WORKSPACE_SLUG"
  "PLANE_PROJECT"
  "PLANE_STATE_UUID_INITIAL"
  "PLANE_STATE_UUID_FINAL"
  "PLANE_STATE_UUID_BLOCKED"
  "PLANE_REPO_ROOT"
  "MAC_B_WRAPPER_PATH"
)

for var in "${required_env[@]}"; do
  if [[ -z "${!var:-}" ]]; then
    echo "RESULT=FAIL reason=missing_env:${var}"
    exit 1
  fi
done

if [[ ! -f "${PLANE_TASKS_PATH}" ]]; then
  echo "RESULT=FAIL reason=missing_tasks_path:${PLANE_TASKS_PATH}"
  exit 1
fi

wid_lookup() {
  local task_id="$1"
  python3 - <<'PY' "${task_id}"
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

task_id = sys.argv[1]
doc = Path("docs/mswea/contracts/plane_wid_map_phase1_v1.md")
text = doc.read_text(encoding="utf-8")
matches = re.findall(r"```json\s*(.*?)\s*```", text, re.DOTALL)
if len(matches) != 1:
    print("ERROR=wid_map_json_fence", file=sys.stderr)
    sys.exit(2)
data = json.loads(matches[0])
wid_map = data.get("wid_map", [])
for entry in wid_map:
    if entry.get("task_id") == task_id:
        print(entry.get("wid", ""))
        sys.exit(0)
print("ERROR=wid_not_found", file=sys.stderr)
sys.exit(3)
PY
}

remote_output_root="${CLOSE_LOOP_REMOTE_OUTPUT_ROOT:-/tmp/close-loop-output}"
local_evidence_root="${CLOSE_LOOP_LOCAL_EVIDENCE_ROOT:-/tmp/close-loop-evidence}"
max_tasks="${CLOSE_LOOP_MAX_TASKS:-0}"
executed_count=0

mac_b_wrapper_path="${MAC_B_WRAPPER_PATH/\$HOME/${HOME}}"

while IFS=$'\t' read -r task_id project domain action _rest; do
  task_id="${task_id%$'\r'}"
  project="${project%$'\r'}"
  domain="${domain%$'\r'}"
  action="${action%$'\r'}"

  if [[ -z "${task_id}" || "${task_id}" == "task_id" ]]; then
    continue
  fi
  if [[ "${action}" != "execute" ]]; then
    continue
  fi
  if [[ -z "${project}" || -z "${domain}" ]]; then
    echo "RESULT=FAIL reason=missing_columns:${task_id}"
    exit 1
  fi

  if [[ "${max_tasks}" -gt 0 && "${executed_count}" -ge "${max_tasks}" ]]; then
    break
  fi

  wid=""
  if ! wid="$(wid_lookup "${task_id}")"; then
    wid=""
  fi
  if [[ -z "${wid}" || ! "${wid}" =~ ^P[0-9]+- ]]; then
    wid="${CLOSE_LOOP_MATCH_TOKEN_OVERRIDE:-${task_id}}"
  fi

  executed_count=$((executed_count + 1))
  echo "TASK_EXEC_START=${task_id}"

  task_stdout="/tmp/${task_id}_stdout.txt"
  task_payload="/tmp/${task_id}_payload.json"
  : > "${task_stdout}"

  remote_output_dir="${remote_output_root}/${task_id}"
  remote_command="SYSTEM_ROLE=MAC_B_PLANE \
PLANE_BASE='${PLANE_BASE}' \
PLANE_WORKSPACE_SLUG='${PLANE_WORKSPACE_SLUG}' \
PLANE_PROJECT='${PLANE_PROJECT}' \
PLANE_STATE_UUID_INITIAL='${PLANE_STATE_UUID_INITIAL}' \
PLANE_STATE_UUID_FINAL='${PLANE_STATE_UUID_FINAL}' \
PLANE_STATE_UUID_BLOCKED='${PLANE_STATE_UUID_BLOCKED}' \
PLANE_MATCH_TOKEN='${wid}' \
PLANE_OUTPUT_DIR='${remote_output_dir}' \
PLANE_REGISTRY_PATH='${PLANE_REGISTRY_PATH:-}' \
PLANE_TOKEN_PATH='${PLANE_TOKEN_PATH:-}' \
PLANE_REPO_ROOT='${PLANE_REPO_ROOT}' \
MAC_B_WRAPPER_PATH='${MAC_B_WRAPPER_PATH}' \
bash '${mac_b_wrapper_path}'"

  emit_cmd=(
    scripts/tools/emit_sealed_payload_v1.sh
    --task-id "${task_id}"
    --guard-result PASS
    --stdout-path "${task_stdout}"
    --payload-path "${task_payload}"
    --remote-host "${PLANE_SSH_HOST}"
    --remote-user "${PLANE_SSH_USER}"
    --ssh-port "${PLANE_SSH_PORT}"
    --remote-command "${remote_command}"
  )
  if [[ -n "${PLANE_SSH_IDENTITY:-}" ]]; then
    emit_cmd+=(--ssh-identity "${PLANE_SSH_IDENTITY}")
  fi

  "${emit_cmd[@]}" | tee "${task_stdout}"

  if ! rg -q "WRITEBACK_OK=true" "${task_stdout}"; then
    echo "RESULT=FAIL reason=writeback_not_ok:${task_id}"
    exit 1
  fi
  if ! rg -q "IDEMPOTENCY_RESULT=PASS" "${task_stdout}"; then
    echo "RESULT=FAIL reason=idempotency_not_pass:${task_id}"
    exit 1
  fi
  if ! rg -q "DRIFT_FOUND=0" "${task_stdout}"; then
    echo "RESULT=FAIL reason=drift_found:${task_id}"
    exit 1
  fi

  local_evidence_dir="${local_evidence_root}/${task_id}"
  mkdir -p "${local_evidence_dir}"

  scp_opts=(-o BatchMode=yes -P "${PLANE_SSH_PORT}")
  if [[ -n "${PLANE_SSH_IDENTITY:-}" ]]; then
    scp_opts+=(-i "${PLANE_SSH_IDENTITY}")
  fi

  scp "${scp_opts[@]}" "${PLANE_SSH_USER}@${PLANE_SSH_HOST}:${remote_output_dir}/status.json" "${local_evidence_dir}/status.json"
  scp "${scp_opts[@]}" "${PLANE_SSH_USER}@${PLANE_SSH_HOST}:${remote_output_dir}/handoff.json" "${local_evidence_dir}/handoff.json"
  scp "${scp_opts[@]}" "${PLANE_SSH_USER}@${PLANE_SSH_HOST}:${remote_output_dir}/idempotency_report.json" "${local_evidence_dir}/idempotency_report.json"
  scp "${scp_opts[@]}" "${PLANE_SSH_USER}@${PLANE_SSH_HOST}:${remote_output_dir}/drift_report.json" "${local_evidence_dir}/drift_report.json"

  echo "TASK_EXEC_RESULT=PASS"
done < "${PLANE_TASKS_PATH}"

if [[ "${executed_count}" -eq 0 ]]; then
  echo "RESULT=FAIL reason=no_execute_tasks"
  exit 1
fi

echo "RESULT=PASS"
