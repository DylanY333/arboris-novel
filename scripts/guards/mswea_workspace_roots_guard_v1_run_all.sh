#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

TASK_ID="MSWEA-GOV-ROOTS-001"
DOC_PATH="docs/mswea/standards/workspace_roots_standard_v1.md"

pass() {
  echo "POLICY_MSWEA_GOV_ROOTS_001=PASS"
  echo "exit=0"
  exit 0
}

fail() {
  echo "POLICY_MSWEA_GOV_ROOTS_001=FAIL"
  echo "exit=1"
  exit 1
}

echo "TASK_ID=${TASK_ID}"

echo "CANONICAL_MSWEA_ROOT=tools/mswea"

test -f "${DOC_PATH}" || fail

rg -n "CANONICAL_MSWEA_ROOT = tools/mswea" "${DOC_PATH}" >/dev/null || fail
rg -n "LEGACY_HARNESS_ROOT = tools/mini-swe-agent" "${DOC_PATH}" >/dev/null || fail
rg -n "scripts/tools/mswea_runner_v2.py" "${DOC_PATH}" >/dev/null || fail
rg -n "scripts/guards/" "${DOC_PATH}" >/dev/null || fail
rg -n "tools/mini-swe-agent/\.git MAY exist" "${DOC_PATH}" >/dev/null || fail
rg -n "nested repo boundary" "${DOC_PATH}" >/dev/null || fail

if [ -d runner ]; then
  fail
fi
if [ -d guards ]; then
  fail
fi
if [ -f main ]; then
  fail
fi

if [ ! -d tools/mswea ]; then
  fail
fi
if [ ! -d tools/mswea/mswea_core ]; then
  fail
fi
if [ ! -d tools/mswea/tests ]; then
  fail
fi
if [ ! -d tools/mini-swe-agent ]; then
  fail
fi

if [ -d tools/mini-swe-agent/.git ]; then
  echo "NESTED_REPO_LEGACY_HARNESS=1"
else
  echo "NESTED_REPO_LEGACY_HARNESS=0"
fi

pass
