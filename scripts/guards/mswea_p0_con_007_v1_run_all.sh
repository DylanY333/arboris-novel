#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
DOC="${ROOT}/docs/mswea/contracts/handoff_packet_contract_v1.md"

if [[ ! -f "${DOC}" ]]; then
  echo "FAIL: missing handoff packet contract"
  exit 1
fi

required=(
  "task_id"
  "job_id"
  "state"
  "last_cmd"
  "stdout_ref"
  "patch_ref"
  "blockers"
  "next_steps"
  "Required Fields"
)

for h in "${required[@]}"; do
  if ! rg -n -F "${h}" "${DOC}" >/dev/null; then
    echo "FAIL: missing '${h}'"
    exit 1
  fi
done

echo "PASS"
