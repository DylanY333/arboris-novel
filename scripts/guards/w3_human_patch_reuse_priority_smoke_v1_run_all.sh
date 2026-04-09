#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TASK_ID="W3-HUMAN-PATCH-REUSE-SMOKE-020"
TARGET_FILE="docs/UPGRADE.md"

fail() {
  echo "RESULT=FAIL reason=$1" >&2
  exit 1
}

prep_out="$(TASK_ID="${TASK_ID}" TARGET_FILE="${TARGET_FILE}" bash "${ROOT}/scripts/tools/w3_l2b_prepare_v1.sh" 2>&1)" || true
if ! echo "${prep_out}" | rg -q '^RESULT=PASS'; then
  echo "${prep_out}"
  fail "l2b_prepare_failed"
fi

L2B_DIR="$(echo "${prep_out}" | rg '^L2B_DIR=' | tail -n1 | cut -d= -f2-)"
[[ -n "${L2B_DIR}" && -d "${L2B_DIR}" ]] || fail "l2b_dir_missing"

if [[ ! -d "${L2B_DIR}/repo" ]]; then
  git -C "${ROOT}" worktree add --detach "${L2B_DIR}/repo" HEAD >/dev/null 2>&1 || fail "worktree_add_failed"
fi

confirm_out="$(TASK_ID="${TASK_ID}" bash "${ROOT}/scripts/tools/w3_human_confirm_v1.sh" 2>&1)" || true
if ! echo "${confirm_out}" | rg -q '^RESULT=PASS'; then
  echo "${confirm_out}"
  fail "human_confirm_failed"
fi

repo="${L2B_DIR}/repo"
echo "# WF-020 reuse smoke $(date -u +%Y%m%dT%H%M%SZ)" >> "${repo}/${TARGET_FILE}"

patch_out="$(L2B_DIR="${L2B_DIR}" bash "${ROOT}/scripts/tools/w3_human_patch_v1.sh" 2>&1)" || true
if ! echo "${patch_out}" | rg -q '^RESULT=PASS'; then
  echo "${patch_out}"
  fail "human_patch_failed"
fi
if ! echo "${patch_out}" | rg -q '^HUMAN_PATCH_OK=true'; then
  echo "${patch_out}"
  fail "human_patch_not_ok"
fi

loop_out="$(
  cd "${ROOT}"
  CODEX_HOME=/nonexistent \
  MODE=drain \
  AUTO_CODE_CONFIRM_POLICY=allowlist \
  AUTO_CODE_CONFIRM_ALLOWLIST="${TASK_ID}" \
  W3_STOP_AFTER_STAGE=pre_l3 \
  bash scripts/tools/w3_loop_daemon_v1.sh
)" || true

echo "${loop_out}"

if ! echo "${loop_out}" | rg -q '^HUMAN_PATCH_REUSE=true$'; then
  fail "missing_human_patch_reuse_true"
fi
if ! echo "${loop_out}" | rg -q '^PATCH_SOURCE=human_patch$'; then
  fail "missing_patch_source_human_patch"
fi
if ! echo "${loop_out}" | rg -q '^CODEX_ENV_GUARD_OK=skipped$'; then
  fail "missing_codex_env_guard_skipped"
fi
if ! echo "${loop_out}" | rg -q '^CODEX_ENV_GUARD_REASON=human_patch_reuse$'; then
  fail "missing_codex_env_guard_reason"
fi
if ! echo "${loop_out}" | rg -q '(^| )CODEX_RUNS=0($| )'; then
  fail "missing_codex_runs_zero"
fi
if echo "${loop_out}" | rg -q 'SKIP_REASON=codex_env_not_ready'; then
  fail "unexpected_codex_env_not_ready"
fi
if ! echo "${loop_out}" | rg -q '^RESULT=PASS stage_stop=pre_l3$'; then
  fail "missing_pre_l3_stop_marker"
fi

echo "SMOKE_TASK_ID=${TASK_ID}"
echo "SMOKE_L2B_DIR=${L2B_DIR}"
echo "RESULT=PASS"
