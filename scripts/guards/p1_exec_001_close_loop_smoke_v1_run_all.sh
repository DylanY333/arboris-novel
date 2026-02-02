#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
cd "${ROOT}"

ssot_path="docs/mswea/contracts/close_loop_env_ssot_v1.md"
if [[ -f "${ssot_path}" ]]; then
  if ! ssot_exports="$(python3 - <<'PY'
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

text = Path("docs/mswea/contracts/close_loop_env_ssot_v1.md").read_text(encoding="utf-8")
matches = re.findall(r"```json\s*(.*?)\s*```", text, re.DOTALL)
if len(matches) != 1:
    sys.exit(1)
data = json.loads(matches[0])
defaults = data.get("defaults", {})
if not isinstance(defaults, dict):
    sys.exit(1)

for key in (
    "PLANE_SSH_HOST",
    "PLANE_SSH_USER",
    "PLANE_SSH_PORT",
    "PLANE_WORKSPACE_SLUG",
    "PLANE_PROJECT",
    "PLANE_BASE_MAC_B_ONLY",
    "MAC_B_WRAPPER_PATH",
    "PLANE_REPO_ROOT",
):
    if os.environ.get(key):
        continue
    val = defaults.get(key, "")
    if isinstance(val, str) and val.strip():
        print(f"{key}={val.strip()}")
PY
)"; then
    echo "RESULT=FAIL reason=ssot_parse_failed"
    exit 1
  fi
  while IFS= read -r line; do
    if [[ -n "${line}" ]]; then
      export "${line}"
    fi
  done <<< "${ssot_exports}"
fi

if [[ -z "${PLANE_BASE:-}" && -n "${PLANE_BASE_MAC_B_ONLY:-}" ]]; then
  export PLANE_BASE="${PLANE_BASE_MAC_B_ONLY}"
fi

if [[ -z "${PLANE_STATE_UUID_INITIAL:-}" || -z "${PLANE_STATE_UUID_FINAL:-}" || -z "${PLANE_STATE_UUID_BLOCKED:-}" ]]; then
  if ! state_exports="$(python3 - <<'PY'
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

def read_json_fence(path: str) -> dict:
    text = Path(path).read_text(encoding="utf-8")
    matches = re.findall(r"```json\s*(.*?)\s*```", text, re.DOTALL)
    if len(matches) != 1:
        raise ValueError("expected single json fence")
    return json.loads(matches[0])

project = os.environ.get("PLANE_PROJECT", "").strip()
if not project:
    sys.exit(1)

rules_doc = read_json_fence("docs/mswea/contracts/close_loop_env_ssot_v1.md")
rules = rules_doc.get("rules", {})
map_path = rules.get("PLANE_STATE_UUID_MAP_PATH", "").strip()
if not map_path:
    sys.exit(1)

state_map = read_json_fence(map_path)
project_map = state_map.get(project)
if not isinstance(project_map, dict):
    sys.exit(1)

key_map = {
    "PLANE_STATE_UUID_INITIAL": "Idea/Input",
    "PLANE_STATE_UUID_FINAL": "Done/Sealed",
    "PLANE_STATE_UUID_BLOCKED": "Blocked",
}

for env_key, map_key in key_map.items():
    if os.environ.get(env_key):
        continue
    val = project_map.get(map_key, "")
    if isinstance(val, str) and val.strip():
        print(f"{env_key}={val.strip()}")
PY
)"; then
    echo "RESULT=FAIL reason=uuid_map_parse_failed"
    exit 1
  fi
  while IFS= read -r line; do
    if [[ -n "${line}" ]]; then
      export "${line}"
    fi
  done <<< "${state_exports}"
fi

required_env=(
  "PLANE_SSH_HOST"
  "PLANE_SSH_USER"
  "PLANE_SSH_PORT"
  "PLANE_BASE"
  "PLANE_WORKSPACE_SLUG"
  "PLANE_PROJECT"
  "PLANE_STATE_UUID_INITIAL"
  "PLANE_STATE_UUID_FINAL"
  "PLANE_STATE_UUID_BLOCKED"
  "MAC_B_WRAPPER_PATH"
  "PLANE_REPO_ROOT"
)

missing_env=()
for var in "${required_env[@]}"; do
  if [[ -z "${!var:-}" ]]; then
    missing_env+=("${var}")
  fi
done

if [[ "${#missing_env[@]:-0}" -gt 0 ]]; then
  IFS=','; echo "RESULT=FAIL reason=missing_env:${missing_env[*]}"
  exit 1
fi

task_id="${CLOSE_LOOP_SMOKE_TASK_ID:-P1-01}"
tasks_path="${PLANE_TASKS_PATH:-/tmp/close-loop-smoke-tasks.tsv}"
local_evidence_root="${CLOSE_LOOP_LOCAL_EVIDENCE_ROOT:-/tmp/close-loop-smoke-evidence}"
remote_output_root="${CLOSE_LOOP_REMOTE_OUTPUT_ROOT:-/tmp/close-loop-output}"

if [[ -z "${PLANE_TASKS_PATH:-}" ]]; then
  cat > "${tasks_path}" <<EOF
task_id	project	domain	action
${task_id}	${PLANE_PROJECT}	${PLANE_WORKSPACE_SLUG}	execute
EOF
fi

paths_file="$(mktemp /tmp/close-loop-allowlist.XXXXXX)"
cat > "${paths_file}" <<EOF
${remote_output_root}/${task_id}/status.json
${remote_output_root}/${task_id}/handoff.json
${remote_output_root}/${task_id}/idempotency_report.json
${remote_output_root}/${task_id}/drift_report.json
${local_evidence_root}/${task_id}/status.json
${local_evidence_root}/${task_id}/handoff.json
${local_evidence_root}/${task_id}/idempotency_report.json
${local_evidence_root}/${task_id}/drift_report.json
EOF

if ! bash scripts/guards/mswea_global_write_allowlist_guard_v1_run_all.sh "${paths_file}"; then
  echo "RESULT=FAIL reason=write_allowlist_guard_failed"
  exit 1
fi
rm -f "${paths_file}"

stdout_path="/tmp/close-loop-smoke-stdout.txt"
: > "${stdout_path}"

PLANE_TASKS_PATH="${tasks_path}" \
CLOSE_LOOP_MAX_TASKS=1 \
CLOSE_LOOP_LOCAL_EVIDENCE_ROOT="${local_evidence_root}" \
CLOSE_LOOP_REMOTE_OUTPUT_ROOT="${remote_output_root}" \
bash scripts/tools/close_loop/batch_close_loop_v1.sh | tee "${stdout_path}"

rg -q "CLOSE_LOOP_START" "${stdout_path}" || { echo "RESULT=FAIL reason=missing_close_loop_start"; exit 1; }
rg -q "WRITEBACK_OK=true" "${stdout_path}" || { echo "RESULT=FAIL reason=writeback_not_ok"; exit 1; }
rg -q "IDEMPOTENCY_RESULT=PASS" "${stdout_path}" || { echo "RESULT=FAIL reason=idempotency_not_pass"; exit 1; }
rg -q "DRIFT_FOUND=0" "${stdout_path}" || { echo "RESULT=FAIL reason=drift_found"; exit 1; }
rg -q "CLOSE_LOOP_END" "${stdout_path}" || { echo "RESULT=FAIL reason=missing_close_loop_end"; exit 1; }

evidence_dir="${local_evidence_root}/${task_id}"
for f in status.json handoff.json idempotency_report.json drift_report.json; do
  if [[ ! -f "${evidence_dir}/${f}" ]]; then
    echo "RESULT=FAIL reason=missing_evidence:${f}"
    exit 1
  fi
done

echo "RESULT=PASS"
