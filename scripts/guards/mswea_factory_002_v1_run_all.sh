#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
TASK_ID="MSWEA-FACTORY-002"
POLICY="PASS"

echo "TASK_ID=${TASK_ID}"

tmp_dir="$(mktemp -d)"
trap 'rm -rf "$tmp_dir"' EXIT

factory_root="${tmp_dir}/factory"
python3 "${ROOT}/scripts/tools/mswea_factory_init_v1.py" --root "${factory_root}"

required_dirs=(
  "projects"
  "git_stations"
  "artifacts"
  "dashboards"
)

if [ ! -f "${factory_root}/registry.json" ]; then
  echo "FAIL: missing registry.json"
  POLICY="FAIL"
fi

for d in "${required_dirs[@]}"; do
  if [ ! -d "${factory_root}/${d}" ]; then
    echo "FAIL: missing dir ${d}"
    POLICY="FAIL"
  fi
done

if ! python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_init_v1.py; then
  POLICY="FAIL"
fi

echo "POLICY_MSWEA_FACTORY_002=${POLICY}"
if [ "${POLICY}" != "PASS" ]; then
  echo "exit=1"
  exit 1
fi

echo "exit=0"
