#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${ROOT}"

TASK_ID="${TASK_ID:-${1:-}}"
CODEX_BIN="${CODEX_BIN:-/Users/dylanyeh/.nvm/versions/node/v22.16.0/bin/codex}"
CODEX_HOME="${CODEX_HOME:-$HOME/.cache/mswea/codex_home_auth}"
MAC_B_HOST="${MAC_B_HOST:-100.113.180.76}"
MAC_B_PORT="${MAC_B_PORT:-22}"
MAC_B_USER="${MAC_B_USER:-dylanyeh}"
W3_ENABLE_MAC_B_SCP="${W3_ENABLE_MAC_B_SCP:-1}"
W3_ENABLE_MAC_B_VERIFY="${W3_ENABLE_MAC_B_VERIFY:-1}"
W3_TRUNK_DRY_RUN="${W3_TRUNK_DRY_RUN:-0}"

TRUNK_L2B_DIR=""
TRUNK_CONFIRM_OK="false"
TRUNK_PATCH_BYTES="0"
TRUNK_DRAIN_HUMAN_PATCH_REUSE="false"
TRUNK_L3_RESULT="SKIP"
TRUNK_L4_RESULT="SKIP"
TRUNK_DONE_DISPATCH_OK="false"
TRUNK_LOCAL_HANDOFF_PAYLOAD=""
TRUNK_MAC_B_STATUS_FILE=""

fail() {
  echo "RESULT=FAIL reason=$1" >&2
  exit 1
}

if [[ -z "${TASK_ID}" ]]; then
  fail "missing_task_id"
fi

echo "TRUNK_TASK_ID=${TASK_ID}"
echo "TRUNK_DRY_RUN=${W3_TRUNK_DRY_RUN}"

echo "== preflight guards =="
bash scripts/guards/ns_scope_guard_v1_run_all.sh
bash scripts/guards/w3_progress_reconcile_v1_run_all.sh
EVIDENCE_PRE_OUT="$(W3_EVIDENCE_GATE_TASKS="${TASK_ID}" bash scripts/guards/w3_evidence_completeness_gate_v1_run_all.sh 2>&1 || true)"
echo "${EVIDENCE_PRE_OUT}"

parse_latest_l2b() {
  local task_id="$1"
  local base="artifacts/w3_l2b/${task_id}"
  [[ -d "${base}" ]] || return 1
  local latest
  latest="$(ls -1 "${base}" 2>/dev/null | grep -E '^[0-9]{8}T[0-9]{6}Z$' | sort | tail -n 1 || true)"
  [[ -n "${latest}" ]] || return 1
  echo "${base}/${latest}"
}

confirm_valid() {
  local receipt_path="$1"
  local task_id="$2"
  local l2b_dir="$3"
  python3 - <<'PY' "${receipt_path}" "${task_id}" "${l2b_dir}"
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

path, task_id, l2b_dir = sys.argv[1:4]
try:
    data = json.load(open(path, encoding="utf-8"))
except Exception:
    print("false")
    raise SystemExit(0)
if data.get("task_id") != task_id:
    print("false")
    raise SystemExit(0)
if str(Path(data.get("l2b_dir", "")).resolve()) != str(Path(l2b_dir).resolve()):
    print("false")
    raise SystemExit(0)
if data.get("result") != "PASS":
    print("false")
    raise SystemExit(0)
exp = data.get("expires_at_utc")
if exp:
    try:
        dt = datetime.strptime(exp, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    except Exception:
        print("false")
        raise SystemExit(0)
    print("true" if datetime.now(timezone.utc) <= dt else "false")
    raise SystemExit(0)
ts = data.get("ts_utc")
if not ts:
    print("false")
    raise SystemExit(0)
try:
    dt = datetime.strptime(ts, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
except Exception:
    print("false")
    raise SystemExit(0)
print("true" if datetime.now(timezone.utc) - dt <= timedelta(minutes=30) else "false")
PY
}

echo "== round A =="
ROUND_A_OUT="$(AUTO_CODE_CONFIRM_POLICY=allowlist AUTO_CODE_CONFIRM_ALLOWLIST="${TASK_ID}" MODE=auto CONFIRM_EXECUTION=no CODEX_BIN="${CODEX_BIN}" CODEX_HOME="${CODEX_HOME}" bash scripts/tools/w3_loop_daemon_v1.sh)"
echo "${ROUND_A_OUT}"
TRUNK_L2B_DIR="$(parse_latest_l2b "${TASK_ID}" || true)"
[[ -n "${TRUNK_L2B_DIR}" ]] || fail "missing_l2b_dir"
echo "TRUNK_L2B_DIR=${TRUNK_L2B_DIR}"

if [[ "${W3_TRUNK_DRY_RUN}" == "1" ]]; then
  echo "TRUNK_CONFIRM_OK=${TRUNK_CONFIRM_OK}"
  echo "TRUNK_PATCH_BYTES=${TRUNK_PATCH_BYTES}"
  echo "TRUNK_DRAIN_HUMAN_PATCH_REUSE=${TRUNK_DRAIN_HUMAN_PATCH_REUSE}"
  echo "TRUNK_L3_RESULT=${TRUNK_L3_RESULT}"
  echo "TRUNK_L4_RESULT=${TRUNK_L4_RESULT}"
  echo "TRUNK_DONE_DISPATCH_OK=${TRUNK_DONE_DISPATCH_OK}"
  echo "TRUNK_LOCAL_HANDOFF_PAYLOAD=${TRUNK_LOCAL_HANDOFF_PAYLOAD}"
  echo "TRUNK_MAC_B_STATUS_FILE=${TRUNK_MAC_B_STATUS_FILE}"
  echo "RESULT=PASS w3_wf_019_trunk_entrypoint_done=true"
  exit 0
fi

echo "== human confirm =="
CONFIRM_OUT="$(TASK_ID="${TASK_ID}" bash scripts/tools/w3_human_confirm_v1.sh)"
echo "${CONFIRM_OUT}"
CONFIRM_RECEIPT="${TRUNK_L2B_DIR}/confirm.receipt.json"
[[ -s "${CONFIRM_RECEIPT}" ]] || fail "missing_confirm_receipt"
[[ "$(confirm_valid "${CONFIRM_RECEIPT}" "${TASK_ID}" "${TRUNK_L2B_DIR}")" == "true" ]] || fail "confirm_receipt_invalid"
TRUNK_CONFIRM_OK="true"

echo "== human patch input required =="
echo "EDIT_TARGET=${TRUNK_L2B_DIR}/repo/docs/UPGRADE.md"
echo "Press Enter after you finish editing in L2B worktree..."
read -r _

echo "== human patch =="
HP_OUT="$(TASK_ID="${TASK_ID}" L2B_DIR="${TRUNK_L2B_DIR}" bash scripts/tools/w3_human_patch_v1.sh)"
echo "${HP_OUT}"
[[ -s "${TRUNK_L2B_DIR}/human_patch.receipt.json" ]] || fail "missing_human_patch_receipt"
[[ -s "${TRUNK_L2B_DIR}/proposed.patch" ]] || fail "missing_proposed_patch"
TRUNK_PATCH_BYTES="$(wc -c < "${TRUNK_L2B_DIR}/proposed.patch" | tr -d ' ')"
[[ "${TRUNK_PATCH_BYTES}" -gt 0 ]] || fail "empty_proposed_patch"

echo "== round B drain =="
ROUND_B_OUT="$(AUTO_CODE_CONFIRM_POLICY=allowlist AUTO_CODE_CONFIRM_ALLOWLIST="${TASK_ID}" MODE=drain CONFIRM_EXECUTION=yes CODEX_BIN="${CODEX_BIN}" CODEX_HOME="${CODEX_HOME}" bash scripts/tools/w3_loop_daemon_v1.sh)"
echo "${ROUND_B_OUT}"

if echo "${ROUND_B_OUT}" | grep -q '^HUMAN_PATCH_REUSE=true$'; then
  TRUNK_DRAIN_HUMAN_PATCH_REUSE="true"
fi
TRUNK_L3_RESULT="$(echo "${ROUND_B_OUT}" | grep -E '^L3_RESULT=' | tail -n1 | cut -d= -f2 | awk '{print $1}' || echo SKIP)"
TRUNK_L4_RESULT="$(echo "${ROUND_B_OUT}" | grep -E '^L4_RESULT=' | tail -n1 | cut -d= -f2 | awk '{print $1}' || echo SKIP)"
if echo "${ROUND_B_OUT}" | grep -q '^DONE_DISPATCH_OK=true$'; then
  TRUNK_DONE_DISPATCH_OK="true"
fi

[[ "${TRUNK_DRAIN_HUMAN_PATCH_REUSE}" == "true" ]] || fail "human_patch_not_reused"
[[ "${TRUNK_L3_RESULT}" == "PASS" ]] || fail "l3_not_pass"

OUTBOX="${HOME}/plane_import/handoff_outbox"
[[ -d "${OUTBOX}" ]] || fail "missing_handoff_outbox"
TRUNK_LOCAL_HANDOFF_PAYLOAD="$(ls -t "${OUTBOX}"/w3_seal_writebacks."${TASK_ID}".*.json 2>/dev/null | head -n 1 || true)"
[[ -n "${TRUNK_LOCAL_HANDOFF_PAYLOAD}" ]] || fail "missing_handoff_payload"

if [[ "${W3_ENABLE_MAC_B_SCP}" == "1" ]]; then
  dst_name="$(basename "${TRUNK_LOCAL_HANDOFF_PAYLOAD}")"
  scp -P "${MAC_B_PORT}" "${TRUNK_LOCAL_HANDOFF_PAYLOAD}" "${MAC_B_USER}@${MAC_B_HOST}:/Users/${MAC_B_USER}/plane_import/inbox/${dst_name}"
  if [[ "${W3_ENABLE_MAC_B_VERIFY}" == "1" ]]; then
    verify_out="$(ssh -p "${MAC_B_PORT}" "${MAC_B_USER}@${MAC_B_HOST}" "TASK_ID='${TASK_ID}' bash /Users/${MAC_B_USER}/Dev/Projects/arboris-novel-v1.1.0-enhanced/scripts/runbooks/w3_mac_b_done_sealed_verify_v1.sh '${TASK_ID}'" 2>&1 || true)"
    echo "${verify_out}"
    TRUNK_MAC_B_STATUS_FILE="$(echo "${verify_out}" | grep -E '^STATUS_FILE=' | tail -n1 | cut -d= -f2- || true)"
    echo "${verify_out}" | grep -q '^RESULT=PASS mac_b_done_sealed_verified=true$' || fail "mac_b_verify_failed"
  fi
fi

echo "TRUNK_CONFIRM_OK=${TRUNK_CONFIRM_OK}"
echo "TRUNK_PATCH_BYTES=${TRUNK_PATCH_BYTES}"
echo "TRUNK_DRAIN_HUMAN_PATCH_REUSE=${TRUNK_DRAIN_HUMAN_PATCH_REUSE}"
echo "TRUNK_L3_RESULT=${TRUNK_L3_RESULT}"
echo "TRUNK_L4_RESULT=${TRUNK_L4_RESULT}"
echo "TRUNK_DONE_DISPATCH_OK=${TRUNK_DONE_DISPATCH_OK}"
echo "TRUNK_LOCAL_HANDOFF_PAYLOAD=${TRUNK_LOCAL_HANDOFF_PAYLOAD}"
echo "TRUNK_MAC_B_STATUS_FILE=${TRUNK_MAC_B_STATUS_FILE}"
echo "RESULT=PASS w3_wf_019_trunk_entrypoint_done=true"
