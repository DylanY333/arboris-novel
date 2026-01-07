#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
TASK_ID="MSWEA-P3-IMPL-010"
POLICY="PASS"

allowed_paths=(
  "tools/mswea/mswea_core/policy_pack/compiler_v1.py"
  "tools/mswea/tests/test_policy_pack_compiler_v1.py"
  "scripts/guards/mswea_p3_impl_010_v1_run_all.sh"
)

cd "${ROOT}"

echo "TASK_ID=${TASK_ID}"

status_lines=$(git status --porcelain)
if [ -n "${status_lines}" ]; then
  while IFS= read -r line; do
    path="${line:3}"
    allowed=0
    for allowed_path in "${allowed_paths[@]}"; do
      if [ "${path}" = "${allowed_path}" ]; then
        allowed=1
        break
      fi
      if [[ "${allowed_path}" == "${path}"* ]]; then
        allowed=1
        break
      fi
    done
    if [ "${allowed}" -ne 1 ]; then
      POLICY="FAIL"
      break
    fi
  done <<< "${status_lines}"
fi

if ! python3 -m pytest -q -o addopts= tools/mswea/tests/test_policy_pack_compiler_v1.py; then
  POLICY="FAIL"
fi

echo "POLICY_MSWEA_P3_IMPL_010=${POLICY}"
if [ "${POLICY}" != "PASS" ]; then
  echo "exit=1"
  exit 1
fi

echo "exit=0"
