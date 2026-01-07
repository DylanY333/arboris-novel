#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
DOC="${ROOT}/docs/mswea/contracts/project_adapter_interface_v1.md"

if [[ ! -f "${DOC}" ]]; then
  echo "FAIL: missing project adapter interface"
  exit 1
fi

required=(
  "repo_root_discovery"
  "scope_guard_command"
  "evidence_pack_command"
  "verify_command"
  "artifact_paths"
  "permissions_allowlist"
  "Forbidden Adapter Behaviors"
  "Evidence Command"
)

for h in "${required[@]}"; do
  if ! rg -n -F "${h}" "${DOC}" >/dev/null; then
    echo "FAIL: missing '${h}'"
    exit 1
  fi
done

echo "PASS"
