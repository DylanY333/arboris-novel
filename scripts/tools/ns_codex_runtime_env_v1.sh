#!/usr/bin/env bash
# Normalize Codex runtime env for W3 workflows.
set -euo pipefail

CODEX_HOME_DEFAULT="/Users/dylanyeh/.cache/mswea/codex_home_auth"
CODEX_BIN_DEFAULT="/Users/dylanyeh/.nvm/versions/node/v22.16.0/bin/codex"

export CODEX_HOME_DEFAULT
export CODEX_HOME="${CODEX_HOME:-${CODEX_HOME_DEFAULT}}"
export CODEX_BIN_DEFAULT
export CODEX_BIN="${CODEX_BIN:-${CODEX_BIN_DEFAULT}}"

if [[ "${CODEX_BIN}" != /* ]]; then
  echo "RESULT=FAIL reason=codex_bin_not_absolute"
  exit 1
fi
if [[ "${CODEX_BIN}" == "${HOME}/bin/codex" ]]; then
  echo "RESULT=FAIL reason=wrapper_forbidden"
  exit 1
fi
if [[ ! -x "${CODEX_BIN}" ]]; then
  echo "RESULT=FAIL reason=codex_bin_missing"
  exit 1
fi

bin_dir="$(dirname "${CODEX_BIN}")"
export PATH="/usr/bin:/bin:/usr/sbin:/sbin:${bin_dir}"
export NODE_OPTIONS="${NODE_OPTIONS:---dns-result-order=ipv4first}"
export CODEX_API_KEY="${CODEX_API_KEY:-}"

echo "CODEX_HOME=${CODEX_HOME}"
echo "CODEX_BIN=${CODEX_BIN}"
echo "CODEX_PATH_SANITIZED=true"
if [[ -n "${CODEX_API_KEY}" ]]; then
  echo "CODEX_API_KEY_PRESENT=true"
else
  echo "CODEX_API_KEY_PRESENT=false"
fi
