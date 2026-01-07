#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
TASK_ID="MSWEA-DIST-001"
POLICY="PASS"

cd "${ROOT}"

echo "TASK_ID=${TASK_ID}"

if [ -d "${ROOT}/runner" ]; then
  POLICY="FAIL"
fi
if [ -d "${ROOT}/guards" ]; then
  POLICY="FAIL"
fi
if [ -f "${ROOT}/main" ]; then
  POLICY="FAIL"
fi

VERSION_PATH="${ROOT}/tools/mswea_dist/VERSION"
if [ ! -f "${VERSION_PATH}" ]; then
  POLICY="FAIL"
else
  version=$(cat "${VERSION_PATH}" | tr -d '\n')
  if [ "${version}" != "vnext-0.1" ]; then
    POLICY="FAIL"
  fi
fi

required_paths=(
  "tools/mswea_dist/VERSION"
  "tools/mswea_dist/README.md"
  "tools/mswea_dist/docs/standards/README.md"
  "tools/mswea_dist/docs/contracts/README.md"
  "tools/mswea_dist/docs/ops/README.md"
  "tools/mswea_dist/mswea_core/README.md"
  "tools/mswea_dist/guards/README.md"
  "tools/mswea_dist/bin/README.md"
  "tools/mswea_dist/tests/README.md"
  "tools/mswea_dist/adapters/README.md"
  "tools/mswea_dist/templates/README.md"
)

for path in "${required_paths[@]}"; do
  if [ ! -f "${ROOT}/${path}" ]; then
    POLICY="FAIL"
  fi
done

readme="${ROOT}/tools/mswea_dist/README.md"
if [ ! -f "${readme}" ]; then
  POLICY="FAIL"
else
  rg -n "^## Path Mapping Table$" "${readme}" >/dev/null || POLICY="FAIL"
  rg -n "^## How to consume \(copy-based\)$" "${readme}" >/dev/null || POLICY="FAIL"
  rg -n "^## How to consume \(submodule\)$" "${readme}" >/dev/null || POLICY="FAIL"
  rg -n "^## Project-local overlay \(tools/mswea_project\)$" "${readme}" >/dev/null || POLICY="FAIL"
fi

echo "POLICY_MSWEA_DIST_001=${POLICY}"
if [ "${POLICY}" != "PASS" ]; then
  echo "exit=1"
  exit 1
fi

echo "exit=0"
