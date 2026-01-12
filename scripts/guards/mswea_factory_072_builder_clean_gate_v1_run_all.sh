#!/usr/bin/env bash

source "scripts/guards/_lib/mswea_guard_preamble_v1.sh"

TASK_ID="FACTORY-072-GOV-001"
blocked=0
reasons=()

if compgen -G ".tmp_factory_*" > /dev/null; then
  blocked=1
  reasons+=("TMP_FACTORY_PRESENT")
fi

if [[ -d "artifacts/tmp" ]] && [[ -n "$(ls -A "artifacts/tmp" 2>/dev/null)" ]]; then
  blocked=1
  reasons+=("ARTIFACTS_TMP_NOT_EMPTY")
fi

if [[ -n "$(git status --porcelain --untracked-files=no)" ]]; then
  blocked=1
  reasons+=("GIT_STATUS_DIRTY")
fi

if [[ "$blocked" -eq 1 ]]; then
  policy="BLOCKED"
  exit_code=1
else
  policy="PASS"
  exit_code=0
fi

if [[ "${#reasons[@]}" -gt 0 ]]; then
  IFS=,
  block_reason="${reasons[*]}"
  unset IFS
else
  block_reason=""
fi

echo "TASK_ID=${TASK_ID}"
echo "POLICY_FACTORY_072_GOV_001=${policy}"
echo "BLOCK_REASON=${block_reason}"
echo "exit=${exit_code}"

exit "$exit_code"
