#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

python scripts/tools/read_latest_p3_vrules_guard_v1.py
