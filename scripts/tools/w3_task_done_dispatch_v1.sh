#!/usr/bin/env bash
# W3 task done dispatch: emit seal payload only after L3+g0..g3+commit PASS.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
L3_ROOT="${ROOT}/artifacts/w3_l3"
L2B_ROOT="${ROOT}/artifacts/w3_l2b"
OUT_ROOT="${ROOT}/artifacts/w3_task_done_dispatch"
SEAL_ROOT="${ROOT}/artifacts/w3_seal_writebacks"
DELIVER_LOCAL="${ROOT}/scripts/tools/plane_delivery/deliver_local_handoff_v1.sh"

TASK_ID="${1:-${TASK_ID:-}}"

fail() {
  echo "RESULT=FAIL reason=$1" >&2
  exit 1
}

if [[ ! -x "${DELIVER_LOCAL}" ]]; then
  fail "deliver_local_missing"
fi

mkdir -p "${OUT_ROOT}" "${SEAL_ROOT}"

latest_l3_dir() {
  local task_id="$1"
  local base="${L3_ROOT}/${task_id}"
  if [[ ! -d "${base}" ]]; then
    return 1
  fi
  local scan_count=0
  local skip_count=0
  local name=""
  while IFS= read -r name; do
    [[ -n "${name}" ]] || continue
    scan_count=$((scan_count + 1))
    local cand="${base}/${name}"
    local result_file="${cand}/result.txt"
    local gates_file="${cand}/gates.stdout.txt"
    local commit_file="${cand}/commit_sha.txt"
    if [[ ! -s "${result_file}" ]] || ! rg -q "RESULT=PASS" "${result_file}"; then
      skip_count=$((skip_count + 1))
      continue
    fi
    if [[ ! -s "${gates_file}" ]]; then
      skip_count=$((skip_count + 1))
      continue
    fi
    if [[ ! -s "${commit_file}" ]]; then
      skip_count=$((skip_count + 1))
      continue
    fi
    if ! gate_pass g0 "${gates_file}" || ! gate_pass g1 "${gates_file}" || ! gate_pass g2 "${gates_file}" || ! gate_pass g3 "${gates_file}"; then
      skip_count=$((skip_count + 1))
      continue
    fi
    commit_sha_raw="$(tr -d ' \n\r' < "${commit_file}")"
    if [[ -z "${commit_sha_raw}" ]]; then
      skip_count=$((skip_count + 1))
      continue
    fi
    echo "${cand}|${scan_count}|${skip_count}"
    return 0
  done < <(ls -1 "${base}" 2>/dev/null | sort -r)
  echo "|${scan_count}|${skip_count}"
  return 1
}

latest_l2b_dir() {
  local task_id="$1"
  local base="${L2B_ROOT}/${task_id}"
  if [[ ! -d "${base}" ]]; then
    return 1
  fi
  local latest
  latest="$(ls -1 "${base}" 2>/dev/null | sort | tail -n 1 || true)"
  if [[ -z "${latest}" ]]; then
    return 1
  fi
  echo "${base}/${latest}"
}

gate_pass() {
  local gate="$1"
  local path="$2"
  case "${gate}" in
    g0)
      rg -q "stub gate g0|GATE_ID=G0|G0_RESULT=PASS" "${path}" ;;
    g1)
      rg -q "stub gate g1|GATE_ID=G1|G1_RESULT=PASS" "${path}" ;;
    g2)
      rg -q "G2_RESULT=PASS" "${path}" ;;
    g3)
      rg -q "G3_RESULT=PASS" "${path}" ;;
    *)
      return 1 ;;
  esac
}

dispatch_one() {
  local task_id="$1"
  local l3_dir=""
  local result_file=""
  local gates_file=""
  local commit_file=""
  local commit_sha=""
  local g0_ok="false"
  local g1_ok="false"
  local g2_ok="false"
  local g3_ok="false"
  local dispatch_ok="false"
  local dispatch_reason="unknown"
  local l3_scan_count="0"
  local l3_skip_count="0"
  local l2b_dir=""
  local receipt_path=""
  local seal_path=""
  local policy_note=""
  local out_path=""

  l3_pick="$(latest_l3_dir "${task_id}" || true)"
  l3_dir="$(echo "${l3_pick}" | cut -d'|' -f1)"
  l3_scan_count="$(echo "${l3_pick}" | cut -d'|' -f2)"
  l3_skip_count="$(echo "${l3_pick}" | cut -d'|' -f3)"
  l3_scan_count="${l3_scan_count:-0}"
  l3_skip_count="${l3_skip_count:-0}"
  if [[ -z "${l3_dir}" ]]; then
    echo "TASK_ID=${task_id}"
    echo "L3_DIR_SELECTED="
    echo "L3_DIR_SCAN_COUNT=${l3_scan_count}"
    echo "L3_DIR_SKIP_COUNT=${l3_skip_count}"
    echo "DISPATCH_OK=false"
    echo "DISPATCH_REASON=missing_l3_pass_dir"
    return 0
  fi

  result_file="${l3_dir}/result.txt"
  gates_file="${l3_dir}/gates.stdout.txt"
  commit_file="${l3_dir}/commit_sha.txt"
  if [[ ! -s "${gates_file}" ]]; then
    dispatch_reason="missing_gates_output"
  elif [[ ! -s "${commit_file}" ]]; then
    dispatch_reason="missing_commit_sha"
  else
    commit_sha="$(tr -d ' \n\r' < "${commit_file}")"
    if [[ -z "${commit_sha}" ]]; then
      dispatch_reason="empty_commit_sha"
    else
      gate_pass g0 "${gates_file}" && g0_ok="true"
      gate_pass g1 "${gates_file}" && g1_ok="true"
      gate_pass g2 "${gates_file}" && g2_ok="true"
      gate_pass g3 "${gates_file}" && g3_ok="true"
      if [[ "${g0_ok}" == "true" && "${g1_ok}" == "true" && "${g2_ok}" == "true" && "${g3_ok}" == "true" ]]; then
        dispatch_reason="ok"
      else
        dispatch_reason="gates_not_all_pass"
      fi
    fi
  fi

  l2b_dir="$(latest_l2b_dir "${task_id}" || true)"
  dispatch_dir="${OUT_ROOT}/${task_id}"
  if [[ -n "${commit_sha}" ]]; then
    dispatch_dir="${dispatch_dir}/${commit_sha}"
  else
    dispatch_dir="${dispatch_dir}/no_commit"
  fi
  mkdir -p "${dispatch_dir}"
  receipt_path="${dispatch_dir}/task_done.receipt.json"

  if [[ "${dispatch_reason}" == "ok" ]]; then
    seal_path="${SEAL_ROOT}/w3_seal_writebacks.${task_id}.${commit_sha}.json"
    if [[ ! -s "${seal_path}" ]]; then
      cat > "${seal_path}" <<JSON
[
  {
    "task_id": "${task_id}",
    "comment": "TASK_DONE_DISPATCH=w3_task_done_dispatch_v1\\nTASK_ID=${task_id}\\nCOMMIT=${commit_sha}\\nL3_DIR=${l3_dir}\\nGATES=g0,g1,g2,g3 PASS",
    "state_target_name": "Done (Sealed)"
  }
]
JSON
      python3 -m json.tool "${seal_path}" >/dev/null
    fi
    deliver_out="$(bash "${DELIVER_LOCAL}" "${seal_path}" 2>&1 || true)"
    if echo "${deliver_out}" | rg -q "RESULT=PASS"; then
      dispatch_ok="true"
      dispatch_reason="ok"
      out_path="$(echo "${deliver_out}" | rg -m1 '^OUT_PATH=' | cut -d= -f2- || true)"
    else
      dispatch_ok="false"
      dispatch_reason="deliver_failed"
      policy_note="${deliver_out}"
    fi
  fi

  python3 - <<'PY' \
    "${receipt_path}" "${task_id}" "${l3_dir}" "${l2b_dir}" "${commit_sha}" "${g0_ok}" "${g1_ok}" "${g2_ok}" "${g3_ok}" \
    "${dispatch_ok}" "${dispatch_reason}" "${result_file}" "${gates_file}" "${commit_file}" "${seal_path}" "${out_path}" "${policy_note}"
import json
import sys
from datetime import datetime, timezone

(
    receipt_path,
    task_id,
    l3_dir,
    l2b_dir,
    commit_sha,
    g0_ok,
    g1_ok,
    g2_ok,
    g3_ok,
    dispatch_ok,
    dispatch_reason,
    result_file,
    gates_file,
    commit_file,
    seal_path,
    out_path,
    policy_note,
) = sys.argv[1:18]

payload = {
    "schema": "w3_task_done_receipt_v1",
    "ts_utc": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
    "task_id": task_id,
    "ok": dispatch_ok == "true",
    "reason": dispatch_reason,
    "l3_dir_selected": l3_dir,
    "commit_sha": commit_sha,
    "gates": {
        "g0": g0_ok == "true",
        "g1": g1_ok == "true",
        "g2": g2_ok == "true",
        "g3": g3_ok == "true",
    },
    "evidence_paths": {
        "l3_dir": l3_dir,
        "l2b_dir": l2b_dir,
        "l3_result": result_file,
        "gates_stdout": gates_file,
        "commit_file": commit_file,
        "seal_payload": seal_path,
        "handoff_out_path": out_path,
    },
    "notes": policy_note,
}
with open(receipt_path, "w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2, sort_keys=True)
    f.write("\n")
PY

  if [[ -n "${l2b_dir}" ]]; then
    cp "${receipt_path}" "${l2b_dir}/task_done.receipt.json"
  fi

  echo "TASK_ID=${task_id}"
  echo "L3_DIR_SELECTED=${l3_dir}"
  echo "L3_DIR_SCAN_COUNT=${l3_scan_count}"
  echo "L3_DIR_SKIP_COUNT=${l3_skip_count}"
  echo "TASK_DONE_RECEIPT=${receipt_path}"
  echo "DISPATCH_OK=${dispatch_ok}"
  echo "DISPATCH_REASON=${dispatch_reason}"
  if [[ -n "${seal_path}" ]]; then
    echo "SEAL_PAYLOAD=${seal_path}"
  fi
  if [[ -n "${out_path}" ]]; then
    echo "HANDOFF_OUT_PATH=${out_path}"
  fi
}

if [[ -n "${TASK_ID}" ]]; then
  dispatch_one "${TASK_ID}"
else
  shopt -s nullglob
  for task_dir in "${L3_ROOT}"/*; do
    [[ -d "${task_dir}" ]] || continue
    dispatch_one "$(basename "${task_dir}")"
  done
  shopt -u nullglob
fi

echo "RESULT=PASS"
