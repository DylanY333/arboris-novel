#!/usr/bin/env bash
set -euo pipefail

PKG="@fission-ai/openspec@1.2.0"
prefix="$(npm config get prefix)"
target="${prefix}/bin/openspec"

if [[ -x "${target}" ]]; then
  if "${target}" --help >/dev/null 2>&1; then
    echo "OPENSPEC_CLI_AVAILABLE=1"
    echo "OPENSPEC_BIN=${target}"
    echo "RESULT=PASS"
    exit 0
  fi
fi

if ! npm install -g "${PKG}"; then
  echo "RESULT=FAIL blocker=npm_install_failed" >&2
  exit 1
fi

if [[ ! -x "${target}" ]]; then
  echo "RESULT=FAIL blocker=wrapper_resolution_failed" >&2
  exit 1
fi

if ! "${target}" --help >/dev/null 2>&1; then
  echo "RESULT=FAIL blocker=strict_validation_not_supported" >&2
  exit 1
fi

echo "OPENSPEC_CLI_AVAILABLE=1"
echo "OPENSPEC_BIN=${target}"
echo "RESULT=PASS"
