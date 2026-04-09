#!/usr/bin/env bash
# W3 seal auto-collector smoke guard (dryrun).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
COLLECTOR="${ROOT}/scripts/tools/w3_seal_auto_collect_v1.sh"

fail() {
  local reason="$1"
  local code="${2:-1}"
  echo "RESULT=FAIL reason=${reason}" >&2
  exit "${code}"
}

if [[ -n "$(git -C "${ROOT}" status --porcelain)" ]]; then
  fail "dirty_repo_before_run" 3
fi

if [[ ! -f "${COLLECTOR}" ]]; then
  fail "collector_missing"
fi

if ! grep -q "deliver_taskmap_to_macb_v1.sh" "${COLLECTOR}"; then
  fail "collector_missing_delivery_module"
fi

if grep -q "w3_seal_payload_emit_and_deliver_v1.sh" "${COLLECTOR}"; then
  fail "collector_uses_emitter_directly"
fi

if grep -q "scp\\|ssh" "${COLLECTOR}"; then
  fail "collector_contains_ssh"
fi

outbox="${HOME}/plane_import/handoff_outbox"
outbox_exists_before=0
if [[ -d \"${outbox}\" ]]; then
  outbox_exists_before=1
fi
count_before=0
if [[ -d \"${outbox}\" ]]; then
  count_before=\"$(ls -1A \"${outbox}\" | wc -l | tr -d ' ')\"
fi

out=""
if ! out="$(W3_SEAL_DRYRUN=1 W3_SEAL_DELIVERY_MODE=local_handoff bash "${COLLECTOR}" 2>&1)"; then
  echo "${out}"
  fail "collector_failed"
fi

echo "${out}"

if ! echo "${out}" | grep -q "RESULT=PASS"; then
  fail "missing_result_pass"
fi
if ! echo "${out}" | grep -q "DRYRUN=true"; then
  fail "missing_dryrun"
fi
if ! echo "${out}" | grep -q "TASKS_SELECTED="; then
  fail "missing_tasks_selected"
fi
if ! echo "${out}" | grep -q "TASKS_EMITTED="; then
  fail "missing_tasks_emitted"
fi
if ! echo "${out}" | grep -q "TASKS_DELIVERED="; then
  fail "missing_tasks_delivered"
fi
if ! echo "${out}" | grep -q "DELIVERY_MODE=local_handoff"; then
  fail "missing_delivery_mode"
fi

dirty_after="$(git -C "${ROOT}" status --porcelain | grep -v '^?? artifacts/' || true)"
if [[ -n "${dirty_after}" ]]; then
  fail "workspace_dirty_after_run" 4
fi

if [[ -d "${outbox}" ]]; then
  count_after="$(ls -1A \"${outbox}\" | wc -l | tr -d ' ')"
else
  count_after=0
fi

if [[ "${outbox_exists_before}" -eq 0 && -d "${outbox}" ]]; then
  fail "dryrun_created_outbox"
fi

if [[ "${count_after}" != "${count_before}" ]]; then
  fail "dryrun_wrote_outbox"
fi

echo "RESULT=PASS"
