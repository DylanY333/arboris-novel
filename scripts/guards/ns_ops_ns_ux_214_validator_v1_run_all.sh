#!/usr/bin/env bash
set -euo pipefail
echo "=== NS-UX-214 Advice Scope Boundary (BLOCKING) ==="
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
echo "root=${root}"
cd "${root}"
python3 scripts/tools/ns_ux_214_validator_v1.py
