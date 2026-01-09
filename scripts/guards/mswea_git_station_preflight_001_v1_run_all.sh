#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-GIT-STATION-PREFLIGHT-001"

policy="FAIL"
exit_code=1

violations=0
while IFS= read -r line; do
  path="${line:3}"
  if [[ -n "${path}" ]]; then
    allowed=0
    if [[ "${path}" == "tools/mswea/mswea_core/runner/preflight_v1.py" ]]; then
      allowed=1
    elif [[ "${path}" == "tools/mswea/tests/test_preflight_git_station_gate_v1.py" ]]; then
      allowed=1
    elif [[ "${path}" == "scripts/guards/mswea_git_station_preflight_001_v1_run_all.sh" ]]; then
      allowed=1
    fi
    if [[ "${allowed}" -ne 1 ]]; then
      echo "SCOPE_VIOLATION=${path}"
      violations=1
    fi
  fi
done < <(git status --porcelain)

if [[ "${violations}" -ne 0 ]]; then
  echo "POLICY_MSWEA_GIT_STATION_PREFLIGHT_001=FAIL"
  echo "exit=1"
  exit 1
fi

python3 -m pytest -q -o addopts= tools/mswea/tests/test_preflight_git_station_gate_v1.py
policy="PASS"
exit_code=0

echo "POLICY_MSWEA_GIT_STATION_PREFLIGHT_001=${policy}"
echo "exit=${exit_code}"
exit "$exit_code"
