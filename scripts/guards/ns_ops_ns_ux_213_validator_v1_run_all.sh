#!/usr/bin/env bash
set -euo pipefail
echo "=== NS-UX-213 Advice Trigger Boundary (BLOCKING) ==="
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
echo "root=${root}"
cd "${root}"
python3 scripts/tools/ns_ux_213_validator_v1.py
