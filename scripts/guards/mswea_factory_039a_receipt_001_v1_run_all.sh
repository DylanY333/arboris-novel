#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-039a-RECEIPT-001"

policy="FAIL"
exit_code=1

receipt="docs/mswea/ops/receipts/factory_039a_impl_001_receipt_v1.md"

if [ -f "${receipt}" ]; then
  if rg -n --fixed-strings "TASK_ID=FACTORY-039a-IMPL-001" "${receipt}" >/dev/null \
    && rg -n --fixed-strings "BATCH_COMMIT=5b643b9" "${receipt}" >/dev/null \
    && rg -n --fixed-strings "MAIN_MERGE_COMMIT=1d525cd" "${receipt}" >/dev/null \
    && rg -n --fixed-strings "SCOPE=NO_PRODUCT_CHANGES" "${receipt}" >/dev/null \
    && rg -n --fixed-strings "EVIDENCE=guards_passed" "${receipt}" >/dev/null \
    && rg -n --fixed-strings "RATIONALE=Batch seal executed; receipt restores card-level auditability" "${receipt}" >/dev/null; then
    policy="PASS"
    exit_code=0
  fi
fi

echo "POLICY_FACTORY_039A_RECEIPT_001=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
