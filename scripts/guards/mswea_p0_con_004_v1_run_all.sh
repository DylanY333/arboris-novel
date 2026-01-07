#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
DOC="${ROOT}/docs/mswea/contracts/task_isolation_contract_v1.md"

if [[ ! -f "${DOC}" ]]; then
  echo "FAIL: missing isolation contract"
  exit 1
fi

required=(
  "Worktree Path Template"
  "worktrees/<task_id>/<job_id>"
  "Branch Naming"
  "task/<task_id>"
  "job/<task_id>/<job_id>"
  "Venv / Cache Namespace"
  ".venv/<task_id>/<job_id>"
  ".cache/<task_id>/<job_id>"
  "Cleanup Rules"
  "PASS"
  "FAIL"
  "ABORTED"
)

for h in "${required[@]}"; do
  if ! rg -n -F "${h}" "${DOC}" >/dev/null; then
    echo "FAIL: missing '${h}'"
    exit 1
  fi
done

echo "PASS"
