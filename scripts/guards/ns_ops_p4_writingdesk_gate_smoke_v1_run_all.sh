#!/usr/bin/env bash
set -euo pipefail
echo "=== NS-OPS-P4-WRITINGDESK-GATE-SMOKE-v1 | RUN_ALL ==="
cd "$(git rev-parse --show-toplevel)"
pytest -q -o addopts= backend/tests/writingdesk/test_writingdesk_snapshot_api_v1.py
echo "PASS"
