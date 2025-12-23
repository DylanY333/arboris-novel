#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

# GX precedence: if GX detects an environment/tooling/policy blocker,
# route GX first and stop. Otherwise fall back to G0-G5 router.

set +e
GX_OUT="$(GX_ALLOW_NON_MAIN=1 bash scripts/gates/gx_detect_v1.sh 2>&1)"
GX_EXIT=$?
set -e

if [[ $GX_EXIT -ne 0 ]]; then
  if printf "%s" "$GX_OUT" | rg -n '^gate=GX-' >/dev/null 2>&1; then
    printf "%s\n" "$GX_OUT"
    exit 0
  fi
fi

# No GX detected (or GX output not structured) -> use existing router
bash scripts/gates/route_from_review_v1.sh "$@"
