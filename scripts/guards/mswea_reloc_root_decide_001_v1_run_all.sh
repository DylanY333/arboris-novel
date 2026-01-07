#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

TASK_ID="MSWEA-RELOC-ROOT-DECIDE-001"
REPORT_PATH="artifacts/mswea/reloc_root_decide_001_report.md"

pass() {
  echo "POLICY_MSWEA_RELOC_ROOT_DECIDE_001=PASS"
  echo "exit=0"
  exit 0
}

fail() {
  echo "POLICY_MSWEA_RELOC_ROOT_DECIDE_001=FAIL"
  echo "exit=1"
  exit 1
}

blocked() {
  echo "BLOCKED_BY_ENV_DRIFT=1"
  echo "POLICY_MSWEA_RELOC_ROOT_DECIDE_001=FAIL"
  echo "exit=1"
  exit 1
}

append_report() {
  printf "%s\n" "$1" >> "${REPORT_PATH}"
}

mkdir -p "$(dirname "${REPORT_PATH}")"

: > "${REPORT_PATH}"
append_report "# MSWEA Root Decision Report"
append_report "TASK_ID=${TASK_ID}"
append_report ""
append_report "## Step 0: Preflight"

if ! touch .git/index.lock 2>/dev/null; then
  append_report "- git index.lock not writable"
  blocked
fi
rm -f .git/index.lock
append_report "- git index.lock writable"

append_report ""
append_report "## Step 1: Inventory"
append_report "### Root suspicious entries"
(ls -ld runner guards main mswea* mini-swe-agent* scripts/tools/mswea_runner_v2.py 2>/dev/null || true) \
  | sed 's/^/- /' >> "${REPORT_PATH}"

append_report ""
append_report "### tools/mswea (depth 2)"
if [ -d tools/mswea ]; then
  find tools/mswea -maxdepth 2 -type d -print | sed 's/^/- /' >> "${REPORT_PATH}"
else
  append_report "- MISSING"
fi

append_report ""
append_report "### tools/mini-swe-agent (depth 2)"
if [ -d tools/mini-swe-agent ]; then
  find tools/mini-swe-agent -maxdepth 2 -type d -print | sed 's/^/- /' >> "${REPORT_PATH}"
else
  append_report "- MISSING"
fi

append_report ""
append_report "### Reference search"
append_report "- rg -n tools/mswea -S ."
rg -n "tools/mswea" -S . >> "${REPORT_PATH}" 2>/dev/null || true
append_report "- rg -n tools/mini-swe-agent -S ."
rg -n "tools/mini-swe-agent" -S . >> "${REPORT_PATH}" 2>/dev/null || true
append_report "- rg -n mswea_runner_v2.py -S ."
rg -n "mswea_runner_v2.py" -S . >> "${REPORT_PATH}" 2>/dev/null || true
append_report "- rg -n (^|/)(runner|guards)/ -S scripts tools docs"
rg -n "(^|/)(runner|guards)/" -S scripts tools docs >> "${REPORT_PATH}" 2>/dev/null || true

append_report ""
append_report "## Step 2: Decision"
CANONICAL_ROOT=""
RULE=""

if [ -d tools/mswea/mswea_core ] && [ -d tools/mswea/tests ]; then
  CANONICAL_ROOT="tools/mswea"
  RULE="R1"
elif [ -d tools/mini-swe-agent/src/minisweagent ] && [ -d tools/mini-swe-agent/harness ]; then
  CANONICAL_ROOT="tools/mini-swe-agent"
  RULE="R2"
elif [ -d tools/mswea ] && [ ! -d tools/mini-swe-agent ]; then
  CANONICAL_ROOT="tools/mswea"
  RULE="R3"
elif [ -d tools/mini-swe-agent ] && [ ! -d tools/mswea ]; then
  CANONICAL_ROOT="tools/mini-swe-agent"
  RULE="R3"
else
  append_report "DECISION=AMBIGUOUS"
  append_report "RULE=R4"
  echo "DECISION=AMBIGUOUS"
  fail
fi

append_report "CANONICAL_ROOT=${CANONICAL_ROOT}"
append_report "RULE=${RULE}"

append_report ""
append_report "## Step 3: Relocation"

if [ -f main ]; then
  append_report "- removing repo-root main"
  git rm -f main
else
  append_report "- repo-root main not present"
fi

if [ -d runner ]; then
  append_report "- relocating repo-root runner/"
  mkdir -p "${CANONICAL_ROOT}/runner"
  git mv runner/* "${CANONICAL_ROOT}/runner/" || true
  rmdir runner 2>/dev/null || true
else
  append_report "- repo-root runner/ not present"
fi

if [ -d guards ]; then
  append_report "- relocating repo-root guards/"
  mkdir -p scripts/guards
  git mv guards/* scripts/guards/ || true
  rmdir guards 2>/dev/null || true
else
  append_report "- repo-root guards/ not present"
fi

append_report ""
append_report "## Step 4: Post-conditions"
if [ -e runner ] || [ -e guards ] || [ -e main ]; then
  append_report "- post-condition failed: stray root entries remain"
  fail
fi
append_report "- post-condition ok"

append_report ""
append_report "## Step 5: Targeted verification"
if [ "${CANONICAL_ROOT}" = "tools/mswea" ]; then
  if [ ! -f tools/mswea/tests/test_mswea_runner_executor_v2.py ]; then
    append_report "- missing test: tools/mswea/tests/test_mswea_runner_executor_v2.py"
    fail
  fi
  if [ ! -f tools/mswea/tests/test_mswea_runner_preflight_v1.py ]; then
    append_report "- missing test: tools/mswea/tests/test_mswea_runner_preflight_v1.py"
    fail
  fi
  if [ ! -f tools/mswea/tests/test_mswea_evidence_capture_v2.py ]; then
    append_report "- missing test: tools/mswea/tests/test_mswea_evidence_capture_v2.py"
    fail
  fi
  python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_runner_executor_v2.py
  python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_runner_preflight_v1.py
  python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_evidence_capture_v2.py
else
  append_report "- canonical root not supported by test runner"
  fail
fi

append_report ""
append_report "RESULT=PASS"
pass
