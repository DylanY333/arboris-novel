#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-048a-SSOT-001"

policy="FAIL"
exit_code=1

ssot_path="docs/mswea/contracts/factory_seal_request_ready_json_ssot_v1.md"

if [ ! -f "${ssot_path}" ]; then
  echo "MISSING_SSOT=${ssot_path}"
else
  required_lines=(
    "decision_inbox/seal_requests/"
    "factory_seal_request_v1"
    "request_id"
    "git_station_root"
    "merge_chain"
    "./scripts/guards/mswea_gov_preflight_entry_v1_run_all.sh"
    "Idempotency"
    "READY -> QUEUED -> RUNNING -> DONE"
    "schema_invalid"
  )
  missing=0
  for needle in "${required_lines[@]}"; do
    if ! rg -n -F "${needle}" "${ssot_path}" >/dev/null; then
      echo "MISSING_LINE=${needle}"
      missing=$((missing + 1))
    fi
  done
  if [ "${missing}" -eq 0 ]; then
    policy="PASS"
    exit_code=0
  fi
fi

echo "POLICY_FACTORY_048A_SSOT_001=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
