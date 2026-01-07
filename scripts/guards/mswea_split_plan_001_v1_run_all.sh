#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
TASK_ID="MSWEA-SPLIT-PLAN-001"
POLICY="PASS"
DOC="${ROOT}/docs/mswea/standards/mswea_repo_extraction_plan_ssot_v1.md"

cd "${ROOT}"

echo "TASK_ID=${TASK_ID}"

if [ ! -f "${DOC}" ]; then
  POLICY="FAIL"
else
  rg -n "tools/mswea_dist" "${DOC}" >/dev/null || POLICY="FAIL"
  rg -n "git subtree split" "${DOC}" >/dev/null || POLICY="FAIL"
  rg -n "Target repo name: mswea" "${DOC}" >/dev/null || POLICY="FAIL"
  rg -n "Verification" "${DOC}" >/dev/null || POLICY="FAIL"
fi

echo "POLICY_MSWEA_SPLIT_PLAN_001=${POLICY}"
if [ "${POLICY}" != "PASS" ]; then
  echo "exit=1"
  exit 1
fi

echo "exit=0"
