#!/usr/bin/env bash
set -euo pipefail
echo "=== NS-OPS-NS-UX-235-Validator-v1 | RUN_ALL ==="
cd "$(git rev-parse --show-toplevel)"
python3 scripts/tools/ns_ux_235_validator_v1.py
