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

for key in ("PLANE_SSH_HOST", "PLANE_SSH_USER", "PLANE_SSH_PORT"):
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

if [[ -z "${PLANE_TASKS_PATH:-}" ]]; then
  cat > "${tasks_path}" <<EOF
task_id	project	domain	action
${task_id}	${PLANE_PROJECT}	${PLANE_WORKSPACE_SLUG}	execute
EOF
fi

stdout_path="/tmp/close-loop-smoke-stdout.txt"
: > "${stdout_path}"

PLANE_TASKS_PATH="${tasks_path}" \
CLOSE_LOOP_MAX_TASKS=1 \
CLOSE_LOOP_LOCAL_EVIDENCE_ROOT="${local_evidence_root}" \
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
