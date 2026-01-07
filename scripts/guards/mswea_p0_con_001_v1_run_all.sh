#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
DOC="${ROOT}/docs/mswea/contracts/taskcard_ingest_contract_v1.md"

if [[ ! -f "${DOC}" ]]; then
  echo "FAIL: missing taskcard ingest contract"
  exit 1
fi

required=(
  "Required TaskCard Fields"
  "A (Goal)"
  "B (Workspace Policy)"
  "C (Scope Lock)"
  "D (Evidence Command Pack)"
  "E (Submission Pack)"
  "Scope"
  "Evidence"
  "INVALID_FORMAT"
  "MISSING_SCOPE"
  "MISSING_EVIDENCE"
  "Handoff Requirements"
  "last_cmd"
  "next_steps"
  "blockers"
)

for h in "${required[@]}"; do
  if ! rg -n -F "${h}" "${DOC}" >/dev/null; then
    echo "FAIL: missing '${h}'"
    exit 1
  fi
done

echo "PASS"
