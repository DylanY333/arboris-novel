#!/usr/bin/env bash
set -euo pipefail
echo "=== NS-OPS-MODULE-TAG-COVERAGE-VALIDATOR-v1 | RUN_ALL ==="
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
echo "root=${root}"
cd "${root}"
python3 scripts/tools/module_tag_coverage_validator_v1.py
