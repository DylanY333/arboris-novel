#!/usr/bin/env bash
# Smoke guard for W3 human confirm entrypoint.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TOOL="${ROOT}/scripts/tools/w3_human_confirm_v1.sh"

fail() {
  echo "RESULT=FAIL reason=$1" >&2
  exit 1
}

if [[ -n "$(git -C "${ROOT}" status --porcelain)" ]]; then
  fail "repo_dirty_before"
fi

TASK_ID="W3-HUMAN-CONFIRM-SMOKE"
TS="$(date -u +%Y%m%dT%H%M%SZ)"
L2B_DIR="${ROOT}/artifacts/w3_l2b/${TASK_ID}/${TS}"
REPO_DIR="${L2B_DIR}/repo"

mkdir -p "${L2B_DIR}"

git -C "${ROOT}" worktree add --detach "${REPO_DIR}" >/dev/null
trap 'git -C "${ROOT}" worktree remove -f "${REPO_DIR}" >/dev/null 2>&1 || true; rm -rf "${L2B_DIR}"' EXIT

target_file="docs/UPGRADE.md"
if [[ ! -f "${REPO_DIR}/${target_file}" ]]; then
  fail "target_file_missing_in_repo"
fi

echo "{\"task_id\":\"${TASK_ID}\",\"target_file\":\"${target_file}\"}" > "${L2B_DIR}/meta.json"

echo "smoke human confirm ${TS}" >> "${REPO_DIR}/${target_file}"

out="$({ TASK_ID="${TASK_ID}" bash "${TOOL}"; })"
echo "${out}"

if ! echo "${out}" | rg -q "^HUMAN_CONFIRM=yes$"; then
  fail "missing_marker_human_confirm"
fi
if ! echo "${out}" | rg -q "^L2B_DIR="; then
  fail "missing_marker_l2b_dir"
fi
if ! echo "${out}" | rg -q "^TARGET_FILE="; then
  fail "missing_marker_target_file"
fi
if ! echo "${out}" | rg -q "^PATCH_SHA256="; then
  fail "missing_marker_patch_sha"
fi
if ! echo "${out}" | rg -q "^CHANGED_FILES_COUNT="; then
  fail "missing_marker_changed_files"
fi
if ! echo "${out}" | rg -q "^RESULT=PASS"; then
  fail "missing_result_pass"
fi

if [[ ! -s "${L2B_DIR}/proposed.patch" ]]; then
  fail "missing_patch"
fi
if [[ ! -s "${L2B_DIR}/changed_files.txt" ]]; then
  fail "missing_changed_files"
fi
if [[ ! -s "${L2B_DIR}/confirm.receipt.json" ]]; then
  fail "missing_receipt"
fi

if ! rg -q "^${target_file}$" "${L2B_DIR}/changed_files.txt"; then
  fail "target_file_missing_in_changed_files"
fi
if rg -v -q '^docs/' "${L2B_DIR}/changed_files.txt"; then
  fail "scope_violation"
fi

if [[ -n "$(git -C "${ROOT}" status --porcelain)" ]]; then
  fail "repo_dirty_after"
fi

echo "RESULT=PASS"
