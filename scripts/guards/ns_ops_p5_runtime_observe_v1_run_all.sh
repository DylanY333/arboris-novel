#!/usr/bin/env bash
set -euo pipefail
echo "=== NS-OPS-P5-RUNTIME-OBSERVE-v1 | RUN_ALL ==="
cd "$(git rev-parse --show-toplevel)"
pytest -q -o addopts= backend/tests/advice/test_advice_runtime_smoke_v1.py
echo "PASS"
