#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
DOC="${ROOT}/docs/mswea/contracts/evidence_pack_contract_v2.md"

if [[ ! -f "${DOC}" ]]; then
  echo "FAIL: missing evidence pack contract"
  exit 1
fi

required=(
  "Required Outputs"
  "changes.cached.patch"
  "evidence.stdout"
  "status.json"
  "handoff.json"
  "Path Template"
  "artifacts/<task_id>/changes.cached.patch"
  "artifacts/<task_id>/evidence.stdout"
  "artifacts/<task_id>/status.json"
  "artifacts/<task_id>/handoff.json"
  "ONE Command Replay"
  "Stdout Capture"
)

for h in "${required[@]}"; do
  if ! rg -n -F "${h}" "${DOC}" >/dev/null; then
    echo "FAIL: missing '${h}'"
    exit 1
  fi
done

echo "PASS"
