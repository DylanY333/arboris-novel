#!/usr/bin/env bash
# W3 seal auto-collector: emit task_id-only seal payloads.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
DELIVERY_MODE="${W3_SEAL_DELIVERY_MODE:-local_handoff}"
DELIVER_LOCAL="${ROOT}/scripts/tools/plane_delivery/deliver_local_handoff_v1.sh"
DELIVER_REMOTE="${ROOT}/scripts/tools/plane_delivery/deliver_taskmap_to_macb_v1.sh"
DRYRUN="${W3_SEAL_DRYRUN:-0}"

fail() {
  local reason="$1"
  echo "RESULT=FAIL reason=${reason}" >&2
  exit 1
}

if [[ "${DELIVERY_MODE}" == "local_handoff" ]]; then
  if [[ ! -x "${DELIVER_LOCAL}" ]]; then
    fail "deliver_local_missing"
  fi
else
  if [[ ! -x "${DELIVER_REMOTE}" ]]; then
    fail "deliver_remote_missing"
  fi
fi

commit_log="$(git -C "${ROOT}" log --oneline -n 200 || true)"

has_tag() {
  local tag_name="$1"
  git -C "${ROOT}" tag -l "${tag_name}" | grep -q .
}

log_has() {
  local needle="$1"
  echo "${commit_log}" | grep -F -q "${needle}"
}

whitelist=(
  "W3-PROMPT-TEMPLATE-SSOT-001"
  "W3-L2B-GEN-PROMPT-FIX-002"
  "W3-PROMPT-AUDIT-GATE-003"
)

selected=()
for task_id in "${whitelist[@]}"; do
  if [[ "${task_id}" == "W3-PROMPT-TEMPLATE-SSOT-001" ]]; then
    if has_tag "w3-prompt-template-ssot-v1"; then
      selected+=("${task_id}")
    fi
    continue
  fi

  case "${task_id}" in
    "W3-L2B-GEN-PROMPT-FIX-002")
      if log_has "w3(l2b): generate prompt strictly from SSOT (target_file + gates + evidence)"; then
        selected+=("${task_id}")
      fi
      ;;
    "W3-PROMPT-AUDIT-GATE-003")
      if log_has "w3(prompt): add prompt audit gate v1 (PASS-only before codex)"; then
        selected+=("${task_id}")
      fi
      ;;
  esac
done

echo "DELIVERY_MODE=${DELIVERY_MODE}"

TASKS_SELECTED=0
TASKS_EMITTED=0
TASKS_DELIVERED=0

for task_id in "${selected[@]}"; do
  TASKS_SELECTED=$((TASKS_SELECTED + 1))

  ts="$(date -u '+%Y%m%dT%H%M%SZ')"
  outdir="${ROOT}/artifacts/w3_seal_writebacks"
  mkdir -p "${outdir}"
  local_json="${outdir}/w3_seal_writebacks.${task_id}.${ts}.json"
  commit_sha="$(git -C "${ROOT}" rev-parse --short HEAD 2>/dev/null || true)"
  if [[ -z "${commit_sha}" ]]; then
    fail "missing_commit_sha:${task_id}"
  fi

  cat > "${local_json}" <<JSON
[
  {
    "task_id": "${task_id}",
    "comment": "AUTO_COLLECTOR=w3_seal_auto_collect_v1\\nCOMMIT=${commit_sha}",
    "state_target_name": "Done (Sealed)"
  }
]
JSON

  python3 -m json.tool "${local_json}" >/dev/null
  local_sha="$(shasum -a 256 "${local_json}" | awk '{print $1}')"
  echo "LOCAL_JSON=${local_json}"
  echo "LOCAL_SHA256=${local_sha}"

  TASKS_EMITTED=$((TASKS_EMITTED + 1))

  if [[ "${DRYRUN}" == "1" ]]; then
    continue
  fi

  out=""
  if [[ "${DELIVERY_MODE}" == "local_handoff" ]]; then
    if ! out="$(bash "${DELIVER_LOCAL}" "${local_json}" 2>&1)"; then
      echo "${out}"
      fail "delivery_failed:${task_id}"
    fi
    echo "${out}"
    if ! echo "${out}" | grep -q "DELIVERY_MODE=local_handoff"; then
      fail "delivery_mode_missing:${task_id}"
    fi
    if ! echo "${out}" | grep -q "OUT_PATH="; then
      fail "out_path_missing:${task_id}"
    fi
    if ! echo "${out}" | grep -q "OUT_SHA256="; then
      fail "out_sha_missing:${task_id}"
    fi
  else
    if ! out="$(bash "${DELIVER_REMOTE}" "${local_json}" 2>&1)"; then
      echo "${out}"
      fail "delivery_failed:${task_id}"
    fi
    echo "${out}"
    if ! echo "${out}" | grep -q "DELIVERY_OK=true"; then
      fail "delivery_missing:${task_id}"
    fi
    if ! echo "${out}" | grep -q "REMOTE_PATH="; then
      fail "remote_path_missing:${task_id}"
    fi
    if ! echo "${out}" | grep -q "REMOTE_SHA256="; then
      fail "remote_sha_missing:${task_id}"
    fi
  fi

  TASKS_DELIVERED=$((TASKS_DELIVERED + 1))
done

if [[ "${DRYRUN}" == "1" ]]; then
  echo "DRYRUN=true"
fi

echo "TASKS_SELECTED=${TASKS_SELECTED}"
echo "TASKS_EMITTED=${TASKS_EMITTED}"
echo "TASKS_DELIVERED=${TASKS_DELIVERED}"
echo "RESULT=PASS"
