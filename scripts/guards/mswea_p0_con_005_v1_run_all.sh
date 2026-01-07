#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
DOC="${ROOT}/docs/mswea/contracts/task_state_machine_contract_v1.md"

if [[ ! -f "${DOC}" ]]; then
  echo "FAIL: missing state machine contract"
  exit 1
fi

required=(
  "## States"
  "QUEUED"
  "RUNNING"
  "PASS"
  "FAIL"
  "BLOCKED"
  "NEEDS_REVIEW"
  "ABORTED"
  "## BLOCKED Classification"
  "missing_permissions"
  "external_dependency"
  "conflict"
  "uncertainty"
  "resource_exhausted"
  "handoff.json"
  "next_steps"
)

for h in "${required[@]}"; do
  if ! rg -n -F "${h}" "${DOC}" >/dev/null; then
    echo "FAIL: missing '${h}'"
    exit 1
  fi
done

echo "PASS"
