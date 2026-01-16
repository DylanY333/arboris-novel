#!/usr/bin/env bash
set -euo pipefail
echo "=== NS-OPS-NS-UX-239-Validator-v1 | RUN_ALL ==="
cd "$(git rev-parse --show-toplevel)"
python3 scripts/tools/ns_ux_239_validator_v1.py
