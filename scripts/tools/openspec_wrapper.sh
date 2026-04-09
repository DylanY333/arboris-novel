#!/usr/bin/env bash
set -euo pipefail

prefix="$(npm config get prefix)"
target="${prefix}/bin/openspec"
export PATH="${prefix}/bin:${PATH}"

if [[ ! -x "${target}" ]]; then
  echo "RESULT=FAIL blocker=wrapper_resolution_failed" >&2
  exit 1
fi

resolved="$(PATH="${prefix}/bin:${PATH}" command -v openspec || true)"
if [[ -n "${resolved}" && "${resolved}" != "${target}" ]]; then
  echo "RESULT=FAIL blocker=openspec_binary_mocked resolved=${resolved} expected=${target}" >&2
  exit 1
fi

exec "${target}" "$@"
