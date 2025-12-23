#!/usr/bin/env bash
set -euo pipefail
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

# Pre-freeze phase runs on a feature branch, so allow non-main.
export GX_ALLOW_NON_MAIN=1
bash scripts/gates/gx_detect_v1.sh
