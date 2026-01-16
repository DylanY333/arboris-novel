#!/usr/bin/env bash
set -euo pipefail
echo "=== NS-OPS-P4-EXPLAIN-GATE-SMOKE-v1 | RUN_ALL ==="
cd "$(git rev-parse --show-toplevel)"
pytest -q -o addopts= backend/tests/validators/test_p4_author_visible_gate_v1.py
echo "PASS"
