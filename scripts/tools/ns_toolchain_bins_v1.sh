#!/usr/bin/env bash
set -euo pipefail

export GIT_BIN="${GIT_BIN:-git}"
export PYTHON_BIN="${PYTHON_BIN:-python3}"

echo "GIT_BIN_RESOLVED=${GIT_BIN}"
echo "PYTHON_BIN_RESOLVED=${PYTHON_BIN}"

ns_toolchain_validate_bins() {
  if ! "${GIT_BIN}" --version >/dev/null 2>&1; then
    echo "RESULT=FAIL reason=toolchain_bin_unusable"
    return 2
  fi
  if ! "${PYTHON_BIN}" -V >/dev/null 2>&1; then
    echo "RESULT=FAIL reason=toolchain_bin_unusable"
    return 2
  fi
  return 0
}

if [[ "${NS_TOOLCHAIN_VALIDATE:-0}" == "1" ]]; then
  ns_toolchain_validate_bins
fi
