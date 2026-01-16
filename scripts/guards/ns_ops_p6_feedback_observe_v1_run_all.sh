#!/usr/bin/env bash
set -euo pipefail
echo "=== NS-OPS-P6-FEEDBACK-OBSERVE-v1 | RUN_ALL ==="
cd "$(git rev-parse --show-toplevel)"
pytest -q -o addopts= backend/tests/advice/test_p6_advice_feedback_smoke_v1.py
echo "PASS"
