#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-051-IMPL-001"

policy="FAIL"
exit_code=1

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_gitstation_doctor_fix_v1.py; then
  if rg -n "REASON_CODE=LOCK_FILES_REMOVED|REASON_CODE=REBASE_RESIDUE_REMOVED|REASON_CODE=SWAP_FILES_REMOVED|REASON_CODE=CHECK_ITEM=untracked_files\nACTION=BLOCKED\nREASON_CODE=BLOCKED|REASON_CODE=GUARD_EXEC_BITS_FIXED" scripts/tools/mswea_gitstation_doctor_fix_v1.py >/dev/null; then
    policy="PASS"
    exit_code=0
  fi
fi

echo "POLICY_FACTORY_051_IMPL_001=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
