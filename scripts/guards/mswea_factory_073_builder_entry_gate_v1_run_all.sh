#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

TASK_ID="FACTORY-073-IMPL-001"

set +e
gate_output="$(./scripts/guards/mswea_factory_072_builder_clean_gate_v1_run_all.sh)"
gate_status=$?
set -e

block_reason=""
while IFS= read -r line; do
  case "$line" in
    BLOCK_REASON=*)
      block_reason="${line#BLOCK_REASON=}"
      ;;
  esac
done <<< "${gate_output}"

printf "%s\n" "${gate_output}"

if [[ "${gate_status}" -eq 0 ]]; then
  policy="PASS"
  exit_code=0
else
  policy="BLOCKED"
  exit_code=1
fi

echo "TASK_ID=${TASK_ID}"
echo "POLICY_FACTORY_073_IMPL_001=${policy}"
echo "BLOCK_REASON=${block_reason}"
echo "exit=${exit_code}"
exit "${exit_code}"
