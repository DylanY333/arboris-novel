#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
DOC="${ROOT}/docs/mswea/contracts/factory_registry_ssot_v1.md"
TASK_ID="MSWEA-FACTORY-001"
POLICY="PASS"

echo "TASK_ID=${TASK_ID}"

if [[ ! -f "${DOC}" ]]; then
  echo "FAIL: missing factory registry SSOT"
  POLICY="FAIL"
fi

required=(
  "factory_root: string"
  "projects:"
  "- project_id: string"
  "repo_root: path"
  "git_station_root: path"
  "artifacts_root: path"
  "remote: string"
  "default_branch: string"
  "status: active|paused"
  "Example (ABSOLUTE PATHS)"
)

for h in "${required[@]}"; do
  if ! rg -n -F -- "${h}" "${DOC}" >/dev/null; then
    echo "FAIL: missing '${h}'"
    POLICY="FAIL"
  fi
done

abs_required=(
  "factory_root: /"
  "repo_root: /"
  "git_station_root: /"
  "artifacts_root: /"
)

for h in "${abs_required[@]}"; do
  if ! rg -n -F -- "${h}" "${DOC}" >/dev/null; then
    echo "FAIL: missing absolute path for '${h}'"
    POLICY="FAIL"
  fi
done

echo "POLICY_MSWEA_FACTORY_001=${POLICY}"
if [ "${POLICY}" != "PASS" ]; then
  echo "exit=1"
  exit 1
fi

echo "exit=0"
