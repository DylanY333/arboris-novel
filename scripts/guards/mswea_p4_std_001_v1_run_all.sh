#!/usr/bin/env bash
set -euo pipefail

TASK_ID="MSWEA-P4-STD-001"
DOC_PATH="docs/mswea/standards/guard_naming_directory_standard_v1.md"

pass() {
  echo "POLICY_MSWEA_P4_STD_001=PASS"
  echo "exit=0"
  exit 0
}

fail() {
  echo "POLICY_MSWEA_P4_STD_001=FAIL"
  echo "exit=1"
  exit 1
}

echo "TASK_ID=${TASK_ID}"

test -f "${DOC_PATH}" || fail

rg -n "scripts/guards/" "${DOC_PATH}" >/dev/null || fail
rg -n "mswea__v_run_all.sh" "${DOC_PATH}" >/dev/null || fail
rg -n "POLICY_\*=PASS\|FAIL" "${DOC_PATH}" >/dev/null || fail
rg -n "BLOCKED_BY_\*=1" "${DOC_PATH}" >/dev/null || fail
rg -n "exit=<code>" "${DOC_PATH}" >/dev/null || fail
rg -n "exactly one guard script" "${DOC_PATH}" >/dev/null || fail
rg -n "Template" "${DOC_PATH}" >/dev/null || fail
rg -n '```bash' "${DOC_PATH}" >/dev/null || fail

pass
