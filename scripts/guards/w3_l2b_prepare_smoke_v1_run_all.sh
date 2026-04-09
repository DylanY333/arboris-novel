#!/usr/bin/env bash
# W3 L2B prepare smoke guard.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PREP="${ROOT}/scripts/tools/w3_l2b_prepare_v1.sh"

fail() {
  local reason="$1"
  local code="${2:-1}"
  echo "RESULT=FAIL reason=${reason}" >&2
  exit "${code}"
}

if [[ -n "$(git -C "${ROOT}" status --porcelain)" ]]; then
  fail "dirty_repo_before_run" 3
fi

if [[ ! -f "${PREP}" ]]; then
  fail "missing_prepare_script"
fi

out=""
if ! out="$({
  TASK_ID="W3-L2B-PREP-SMOKE" \
  PLANE_WID="00000000-0000-0000-0000-000000000000" \
  STATE_NAME="Spec Ready" \
  TARGET_FILE="docs/UPGRADE.md" \
  LABELS='["allow:auto-code"]' \
  bash "${PREP}";
} 2>&1)"; then
  echo "${out}"
  fail "prepare_run_failed"
fi

echo "${out}"

l2b_dir="$(printf '%s\n' "${out}" | grep '^L2B_DIR=' | tail -n1 | cut -d= -f2-)"
if [[ -z "${l2b_dir}" ]]; then
  fail "missing_l2b_dir"
fi

prompt_path="${l2b_dir}/prompt.txt"
meta_path="${l2b_dir}/meta.json"

if [[ ! -s "${prompt_path}" ]]; then
  fail "prompt_missing_or_empty"
fi

if [[ ! -s "${meta_path}" ]]; then
  fail "meta_missing_or_empty"
fi

python3 - <<'PY' "${meta_path}"
import json
import sys

path = sys.argv[1]
with open(path, "r", encoding="utf-8") as f:
    data = json.load(f)
if not isinstance(data, dict):
    raise SystemExit("meta_not_object")
if not data.get("task_id"):
    raise SystemExit("missing_task_id")
if not data.get("created_at_utc"):
    raise SystemExit("missing_created_at_utc")
print("META_JSON_OK=true")
PY

echo "L2B_PREP_OK=true"
echo "L2B_DIR=${l2b_dir}"
echo "PROMPT_OK=true"
echo "META_OK=true"
echo "RESULT=PASS"

dirty_after="$(git -C "${ROOT}" status --porcelain | grep -v '^?? artifacts/' || true)"
if [[ -n "${dirty_after}" ]]; then
  fail "workspace_dirty_after_run" 4
fi
