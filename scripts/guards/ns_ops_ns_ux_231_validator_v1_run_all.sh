#!/usr/bin/env bash
set -euo pipefail
echo "=== NS-OPS-NS-UX-231-Validator-v1 | RUN_ALL ==="
cd "$(git rev-parse --show-toplevel)"
python3 scripts/tools/ns_ux_231_validator_v1.py
