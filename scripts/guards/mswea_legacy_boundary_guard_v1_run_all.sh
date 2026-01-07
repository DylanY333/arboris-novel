#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

TASK_ID="MSWEA-GOV-LEGACY-BOUNDARY-001"
DOC_PATH="docs/mswea/standards/legacy_harness_boundary_standard_v1.md"
LEGACY_ROOT="tools/mini-swe-agent"

pass() {
  echo "POLICY_MSWEA_GOV_LEGACY_BOUNDARY_001=PASS"
  echo "exit=0"
  exit 0
}

fail() {
  echo "POLICY_MSWEA_GOV_LEGACY_BOUNDARY_001=FAIL"
  echo "exit=1"
  exit 1
}

echo "TASK_ID=${TASK_ID}"
echo "LEGACY_HARNESS_ROOT=${LEGACY_ROOT}"

test -f "${DOC_PATH}" || fail

rg -n "tools/mini-swe-agent/\*\* is READ-ONLY by default" "${DOC_PATH}" >/dev/null || fail
rg -n "MSWEA_ALLOW_LEGACY_HARNESS_CHANGES=1" "${DOC_PATH}" >/dev/null || fail
rg -n "nested repo boundary" "${DOC_PATH}" >/dev/null || fail
rg -n "\.git MAY exist" "${DOC_PATH}" >/dev/null || fail

if [ -d "${LEGACY_ROOT}/.git" ]; then
  echo "NESTED_REPO_LEGACY_HARNESS=1"
else
  echo "NESTED_REPO_LEGACY_HARNESS=0"
fi

if [ ! -d "${LEGACY_ROOT}" ]; then
  echo "LEGACY_HARNESS_CHANGES_DETECTED=0"
  pass
fi

tracked_changes=""
untracked_changes=""
if command -v git >/dev/null 2>&1; then
  tracked_changes=$(git status --porcelain -- "${LEGACY_ROOT}" || true)
  untracked_changes=$(git ls-files --others --exclude-standard -- "${LEGACY_ROOT}" || true)
else
  untracked_changes=$(find "${LEGACY_ROOT}" -mindepth 1 -maxdepth 3 -name ".git" -prune -o -print -quit 2>/dev/null || true)
fi

changes_detected=0
if [ -n "${tracked_changes}" ]; then
  changes_detected=1
fi
if [ -n "${untracked_changes}" ]; then
  changes_detected=1
fi

echo "LEGACY_HARNESS_CHANGES_DETECTED=${changes_detected}"

if [ "${changes_detected}" -eq 1 ] && [ "${MSWEA_ALLOW_LEGACY_HARNESS_CHANGES:-0}" != "1" ]; then
  fail
fi

pass
