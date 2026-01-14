#!/usr/bin/env bash
set -euo pipefail

echo "TASK_ID=FACTORY-096-IMPL-001"
python3 -m pytest -q tools/mswea/tests/test_mswea_factory_096_e2e_smoke_apply_intent_v1.py
echo "POLICY_FACTORY_096_IMPL_001=PASS"
echo "exit=0"
