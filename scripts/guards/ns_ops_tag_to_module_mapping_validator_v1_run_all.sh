#!/usr/bin/env bash
set -euo pipefail
echo "=== NS-OPS-TAG-TO-MODULE-MAPPING-VALIDATOR-v1 | RUN_ALL ==="
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
echo "root=${root}"
cd "${root}"
python3 scripts/tools/tag_to_module_mapping_validator_v1.py
