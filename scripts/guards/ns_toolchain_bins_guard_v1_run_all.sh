#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
HELPER="${ROOT}/scripts/tools/ns_toolchain_bins_v1.sh"

echo "=== NS-TOOLCHAIN-BINS-GUARD-v1 | RUN_ALL ==="
echo "root=${ROOT}"

if [[ ! -f "${HELPER}" ]]; then
  echo "RESULT=FAIL reason=toolchain_helper_missing"
  exit 2
fi

set +e
source "${HELPER}"
rc=$?
set -e
if [[ $rc -ne 0 ]]; then
  echo "RESULT=FAIL reason=toolchain_helper_missing"
  exit 2
fi

if ! command -v ns_toolchain_validate_bins >/dev/null 2>&1; then
  echo "RESULT=FAIL reason=toolchain_helper_missing"
  exit 2
fi

if ! ns_toolchain_validate_bins; then
  exit 2
fi

echo "RESULT=PASS"
