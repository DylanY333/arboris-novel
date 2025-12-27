#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

TASK_ID="NS-SYS-911-Impl-CI-Dispatch-Smoke-Guard-v1"
WF_MAIN=".github/workflows/task_ci_dispatch_v1.yml"
WF_LIB=".github/workflows/task_ci_dispatch_lib_v1.yml"

pass() { echo "PASS: $1"; }
fail() { echo "FAIL: $1"; exit 1; }

printf "=== %s | RUN_ALL ===\n" "$TASK_ID"

echo
printf "=== EVD-0 workspace status (porcelain) ===\n"
git status --porcelain || true

echo
printf "=== EVD-1 resolver invocation ===\n"
rg -n "python scripts/ci/task_to_ci_resolver_v1\.py" "$WF_LIB" >/dev/null || fail "missing resolver invocation"
pass "resolver invocation"

echo
printf "=== EVD-2 no mapping md parsing ===\n"
if rg -n "task_to_ci_mapping_v1\.md" "$WF_MAIN" "$WF_LIB"; then
  fail "mapping md referenced in workflow"
fi
pass "no mapping md parsing"

echo
printf "=== EVD-3 pytest addopts neutralize ===\n"
rg -n "pytest -q -o addopts=" "$WF_LIB" >/dev/null || fail "missing pytest addopts neutralize"
pass "pytest addopts neutralize"

echo
printf "=== EVD-4 dbqa workflow_call ===\n"
rg -n "uses:\s*\.\/\.github\/workflows\/dbqa\.yml" "$WF_LIB" >/dev/null || fail "missing dbqa workflow_call"
pass "dbqa workflow_call"

echo
printf "=== EVD-5 taskid extraction + fallback ===\n"
rg -n "github\.event\.pull_request\.title" "$WF_MAIN" >/dev/null || fail "missing PR title extraction"
rg -n "github\.event\.head_commit\.message" "$WF_MAIN" >/dev/null || fail "missing commit message fallback"
rg -n "TaskID not found" "$WF_MAIN" >/dev/null || fail "missing TaskID fail path"
pass "taskid extraction + fallback"

echo
printf "PASS\n"
exit 0
