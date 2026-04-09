#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TASK_ID="W3-HUMAN-PATCH-SMOKE-$(date -u +%Y%m%dT%H%M%SZ)"
TARGET_FILE="docs/UPGRADE.md"

fail() {
  echo "RESULT=FAIL reason=$1" >&2
  exit 1
}

prep_out="$(TASK_ID="${TASK_ID}" TARGET_FILE="${TARGET_FILE}" bash "${ROOT}/scripts/tools/w3_l2b_prepare_v1.sh" 2>&1)" || true
if ! echo "${prep_out}" | grep -q '^RESULT=PASS'; then
  echo "${prep_out}"
  fail "l2b_prepare_failed"
fi

L2B_DIR="$(echo "${prep_out}" | grep '^L2B_DIR=' | tail -n1 | cut -d= -f2-)"
[[ -n "${L2B_DIR}" && -d "${L2B_DIR}" ]] || fail "l2b_dir_missing"

if [[ ! -d "${L2B_DIR}/repo" ]]; then
  git -C "${ROOT}" worktree add --detach "${L2B_DIR}/repo" HEAD >/dev/null 2>&1 || fail "worktree_add_failed"
fi

confirm_out="$(TASK_ID="${TASK_ID}" bash "${ROOT}/scripts/tools/w3_human_confirm_v1.sh" 2>&1)" || true
if ! echo "${confirm_out}" | grep -q '^RESULT=PASS'; then
  echo "${confirm_out}"
  fail "human_confirm_failed"
fi

repo="${L2B_DIR}/repo"
echo "# W3 human patch smoke $(date -u +%Y%m%dT%H%M%SZ)" >> "${repo}/${TARGET_FILE}"

pass_out="$(L2B_DIR="${L2B_DIR}" bash "${ROOT}/scripts/tools/w3_human_patch_v1.sh" 2>&1)" || true
if ! echo "${pass_out}" | grep -q '^RESULT=PASS'; then
  echo "${pass_out}"
  fail "human_patch_pass_run_failed"
fi
if ! echo "${pass_out}" | grep -q '^HUMAN_PATCH_OK=true'; then
  echo "${pass_out}"
  fail "missing_human_patch_ok_marker"
fi
if [[ ! -s "${L2B_DIR}/proposed.patch" ]]; then
  fail "proposed_patch_missing"
fi

if ! python3 - <<'PY' "${L2B_DIR}/human_patch.receipt.json"
import json,sys
p=json.load(open(sys.argv[1], encoding='utf-8'))
assert p.get('ok') is True
assert int(p.get('patch_bytes',0)) > 0
PY
then
  fail "receipt_not_ok_true"
fi

git -C "${repo}" checkout -- "${TARGET_FILE}"

fail_out="$(L2B_DIR="${L2B_DIR}" bash "${ROOT}/scripts/tools/w3_human_patch_v1.sh" 2>&1)" || true
if ! echo "${fail_out}" | grep -q '^RESULT=FAIL reason=no_diff'; then
  echo "${fail_out}"
  fail "second_run_not_no_diff"
fi

if ! python3 - <<'PY' "${L2B_DIR}/human_patch.receipt.json"
import json,sys
p=json.load(open(sys.argv[1], encoding='utf-8'))
assert p.get('ok') is False
assert p.get('reason') == 'no_diff'
PY
then
  fail "receipt_not_no_diff"
fi

echo "SMOKE_TASK_ID=${TASK_ID}"
echo "SMOKE_L2B_DIR=${L2B_DIR}"
echo "RESULT=PASS"
