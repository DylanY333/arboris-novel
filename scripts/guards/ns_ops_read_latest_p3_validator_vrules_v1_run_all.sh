#!/usr/bin/env bash
set -euo pipefail
echo "=== NS-OPS-GUARD-ReadLatest-P3-VRules-Impl-v1 | RUN_ALL ==="
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
echo "root=${root}"
cd "${root}"
python3 scripts/tools/read_latest_p3_validator_vrules_v1.py
