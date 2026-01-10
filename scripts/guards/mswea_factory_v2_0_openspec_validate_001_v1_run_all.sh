#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-FACTORY-015_016-PROP-001"

policy="FAIL"
exit_code=1

if openspec validate add-mswea-factory-v2_0 --strict; then
  policy="PASS"
  exit_code=0
fi

echo "POLICY_MSWEA_FACTORY_V2_0_OPENSPEC_VALIDATE_001=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
