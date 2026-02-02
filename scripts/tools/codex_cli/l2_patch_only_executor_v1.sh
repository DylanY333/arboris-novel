#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
TASK_ID="${L2_TASK_ID:-W2-01}"
JOB_PATH="${ROOT}/data/codex_jobs/${TASK_ID}.job.json"
UTC_TS="$(date -u +%Y%m%d_%H%M%S)"
WT_BASE="${ROOT}/artifacts/l2_worktree/${TASK_ID}/${UTC_TS}"
WT_REPO="${WT_BASE}/repo"
EVIDENCE_DIR="${WT_BASE}/evidence"
PLANNED_ACTIONS="${EVIDENCE_DIR}/planned_actions.txt"
PREAPPROVE_OUT="${EVIDENCE_DIR}/preapprove.stdout.txt"
PREAPPROVE_ERR="${EVIDENCE_DIR}/preapprove.stderr.txt"
PREAPPROVE_CODE="${EVIDENCE_DIR}/preapprove.exitcode.txt"
PROMPT_PATH="${EVIDENCE_DIR}/job_prompt.txt"
PATCH_PATH="${WT_BASE}/proposed.patch"
CODEX_BIN="${HOME}/.local/bin/codex"

RESULT="FAIL"
REASON=""
PRINTED=0

cleanup() {
  local exit_code=$?
  set +e
  if [[ -n "${WT_REPO}" && -d "${WT_REPO}" ]]; then
    git worktree remove --force "${WT_REPO}" >/dev/null 2>&1 || true
  fi
  git worktree prune >/dev/null 2>&1 || true
  python3 scripts/tools/wave2_dispatch_switch_v1.py --on >/dev/null 2>&1 || true
  if [[ ${PRINTED} -eq 0 ]]; then
    echo "EVIDENCE_DIR=${EVIDENCE_DIR}"
    if [[ -n "${PATCH_PATH}" ]]; then
      echo "PATCH_PATH=${PATCH_PATH}"
    fi
    if [[ "${RESULT}" == "PASS" ]]; then
      echo "RESULT=PASS"
    else
      if [[ -n "${REASON}" ]]; then
        echo "RESULT=FAIL reason=${REASON}"
      else
        echo "RESULT=FAIL"
      fi
    fi
  fi
  exit ${exit_code}
}
trap cleanup EXIT

if [[ ! -f "${JOB_PATH}" ]]; then
  REASON="missing_job_json"
  exit 1
fi

if [[ -n "$(git status --porcelain)" ]]; then
  REASON="repo_dirty"
  exit 1
fi

mkdir -p "${EVIDENCE_DIR}"

python3 scripts/tools/wave2_dispatch_switch_v1.py --off >/dev/null

cat <<PLANS > "${PLANNED_ACTIONS}"
git rev-parse --show-toplevel
git status --porcelain
python3 scripts/tools/wave2_dispatch_switch_v1.py --off
git worktree add --detach ${WT_REPO} HEAD
python3 scripts/tools/wave2_dispatch_switch_v1.py --on
git diff
git worktree remove --force ${WT_REPO}
git worktree prune
PLANS

preapprove_out="$(python3 scripts/tools/preapprove/check_planned_actions_v1.py --ssot docs/mswea/contracts/preapprove_allowlist_ssot_v1.md --planned "${PLANNED_ACTIONS}" 2>"${PREAPPROVE_ERR}" || true)"
echo "${preapprove_out}" > "${PREAPPROVE_OUT}"
if echo "${preapprove_out}" | rg -q "RESULT=PASS"; then
  echo "0" > "${PREAPPROVE_CODE}"
else
  echo "1" > "${PREAPPROVE_CODE}"
  REASON="preapprove_failed"
  exit 1
fi

python3 - <<'PY' "${JOB_PATH}" "${PROMPT_PATH}" "${TASK_ID}"
from __future__ import annotations

import json
import sys
from importlib.machinery import SourceFileLoader
from pathlib import Path

job_path = Path(sys.argv[1])
prompt_path = Path(sys.argv[2])
task_id = sys.argv[3]

module_path = Path("scripts/tools/codex_cli/codex_cli_exec_adapter_dryrun_v1.py")
loader = SourceFileLoader("codex_cli_exec_adapter_dryrun_v1", str(module_path))
mod = loader.load_module()

job = json.loads(job_path.read_text(encoding="utf-8"))
prompt = mod.render_job_prompt(job, task_id)
prompt_path.write_text(prompt, encoding="utf-8")
PY

cp "${JOB_PATH}" "${EVIDENCE_DIR}/job.json"

mkdir -p "${WT_BASE}"

git worktree add --detach "${WT_REPO}" HEAD >/dev/null

PROMPT_TEXT="$(cat "${PROMPT_PATH}")"
set +e
(
  cd "${WT_REPO}"
  "${CODEX_BIN}" exec "${PROMPT_TEXT}"
) > "${EVIDENCE_DIR}/exec.stdout.txt" 2> "${EVIDENCE_DIR}/exec.stderr.txt"
EXEC_CODE=$?
set -e

echo "${EXEC_CODE}" > "${EVIDENCE_DIR}/exec.exitcode.txt"

(
  cd "${WT_REPO}"
  git diff
) > "${PATCH_PATH}"

if [[ ! -s "${PATCH_PATH}" ]]; then
  REASON="empty_patch"
  exit 1
fi

RESULT="PASS"
PRINTED=1

echo "EVIDENCE_DIR=${EVIDENCE_DIR}"
echo "PATCH_PATH=${PATCH_PATH}"
echo "RESULT=PASS"
exit 0
