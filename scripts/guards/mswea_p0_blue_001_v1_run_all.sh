#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
DOC="${ROOT}/docs/mswea/blueprint/mini_swe_agent_vnext_blueprint_v1.md"

if [[ ! -f "${DOC}" ]]; then
  echo "FAIL: missing blueprint"
  exit 1
fi

required=(
  "## 1) System Intent"
  "## 2) Goals / Non-Goals"
  "## 3) First Principles"
  "## 4) Modes"
  "## 5) Architecture"
  "## 6) Definitions"
  "## 7) Risks & Anti-patterns"
  "## 8) DoD"
)

for h in "${required[@]}"; do
  if ! rg -n -F "${h}" "${DOC}" >/dev/null; then
    echo "FAIL: missing heading ${h}"
    exit 1
  fi
done

echo "PASS"
