#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

TASK_ID="NS-OPS-MSWEA-INT-003"
POLICY_KEY="POLICY_NS_OPS_MSWEA_TASKCARD_SNIPPET_SMOKE_V1"
DOC_PATH="docs/mswea/consumption/taskcard_to_mswea_runner_snippet_v1.md"

pass() {
  echo "${POLICY_KEY}=PASS"
  echo "exit=0"
  exit 0
}

fail() {
  echo "${POLICY_KEY}=FAIL"
  echo "exit=1"
  exit 1
}

echo "TASK_ID=${TASK_ID}"

if [ ! -f "${DOC_PATH}" ]; then
  fail
fi

rg -nF "python3 scripts/tools/mswea_runner_v2.py –guard-path" "${DOC_PATH}" >/dev/null || fail
rg -nF "policy_pack/" "${DOC_PATH}" >/dev/null || fail
rg -nF "closeout/" "${DOC_PATH}" >/dev/null || fail
rg -nF "No Evidence Pack, no completion" "${DOC_PATH}" >/dev/null || fail

pass
