#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-FACTORY-013_014-PROP-001"

policy="FAIL"
exit_code=1

if openspec validate add-mswea-factory-v1_5 --strict; then
  policy="PASS"
  exit_code=0
fi

echo "POLICY_MSWEA_FACTORY_V1_5_OPENSPEC_VALIDATE_001=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
