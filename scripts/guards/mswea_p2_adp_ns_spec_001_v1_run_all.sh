#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
DOC="${ROOT}/docs/mswea/contracts/novel_system_adapter_spec_v1.md"

if [[ ! -f "${DOC}" ]]; then
  echo "FAIL: missing Novel System adapter spec"
  exit 1
fi

required=(
  "adapter_id = \"novel_system\""
  "repo_root_discovery"
  "openspec/"
  "scripts/guards/"
  "scope_guard_command(job)"
  "evidence_pack_command(job)"
  "verify_command(job)"
  "PASS iff guard exit code == 0"
  "FAIL iff guard exit code != 0"
  "stdout MUST be preserved verbatim"
  "permissions_allowlist"
  "bash/python/git"
  "Artifacts Mapping"
  "changes.cached.patch"
  "evidence.stdout"
  "status.json"
  "handoff.json"
  "adapter MUST NOT modify openspec/"
  "adapter MUST NOT bypass Novel System governance guards"
)

for h in "${required[@]}"; do
  if ! rg -n -F -- "${h}" "${DOC}" >/dev/null; then
    echo "FAIL: missing '${h}'"
    exit 1
  fi
done

echo "PASS"
