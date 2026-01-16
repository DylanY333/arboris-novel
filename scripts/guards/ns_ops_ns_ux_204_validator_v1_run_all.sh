#!/usr/bin/env bash
set -euo pipefail
echo "=== NS-OPS-NS-UX-204-Validator-v1 | RUN_ALL ==="
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
echo "root=${root}"
cd "${root}"
python3 scripts/tools/ns_ux_204_validator_v1.py
