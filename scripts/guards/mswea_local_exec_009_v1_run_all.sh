#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-LOCAL-EXEC-009"

policy="FAIL"
exit_code=1

if [ ! -f "docs/mswea/ops/local_exec_rerere_playbook_v1.md" ]; then
  echo "MISSING_DOC=1"
  exit 1
fi

if [ ! -f "scripts/tools/mswea_gitstation_enable_rerere_v1.sh" ]; then
  echo "MISSING_SCRIPT=1"
  exit 1
fi

if [ ! -x "scripts/tools/mswea_gitstation_enable_rerere_v1.sh" ]; then
  echo "SCRIPT_NOT_EXECUTABLE=1"
  exit 1
fi

rg -n "rerere.enabled true" scripts/tools/mswea_gitstation_enable_rerere_v1.sh >/dev/null
rg -n "rerere" docs/mswea/ops/local_exec_rerere_playbook_v1.md >/dev/null

policy="PASS"
exit_code=0

echo "POLICY_MSWEA_LOCAL_EXEC_009=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
