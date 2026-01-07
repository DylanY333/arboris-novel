#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
DOC="${ROOT}/docs/mswea/contracts/multi_task_coordination_schema_v1.md"

if [[ ! -f "${DOC}" ]]; then
  echo "FAIL: missing coordination schema"
  exit 1
fi

required=(
  "parallel_groups"
  "mutex_groups"
  "dependencies"
  "priority"
  "timeout_policy"
  "Scheduling Rules"
  "BLOCKED"
)

for h in "${required[@]}"; do
  if ! rg -n -F "${h}" "${DOC}" >/dev/null; then
    echo "FAIL: missing '${h}'"
    exit 1
  fi
done

echo "PASS"
