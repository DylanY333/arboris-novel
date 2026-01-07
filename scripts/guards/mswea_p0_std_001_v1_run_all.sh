#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
DOC="${ROOT}/docs/mswea/standards/mswea_system_development_standard_v1.md"

if [[ ! -f "${DOC}" ]]; then
  echo "FAIL: missing system development standard"
  exit 1
fi

required=(
  "Roles & Responsibilities"
  "Interactive Mode"
  "Autonomous Mode"
  "Scope / STOP Rules"
  "Evidence Pack Rules"
  "Definition of Done"
  "Compounding Memory"
  "Change Control"
)

for h in "${required[@]}"; do
  if ! rg -n -F "${h}" "${DOC}" >/dev/null; then
    echo "FAIL: missing '${h}'"
    exit 1
  fi
done

echo "PASS"
