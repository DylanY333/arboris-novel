#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-DOCTOR-001"

policy="FAIL"
exit_code=1

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_doctor_v1.py; then
  doctor_output="$(python3 scripts/tools/mswea_doctor_v1.py || true)"
  if rg -n "MSWEA_DOCTOR_OVERALL|GIT_STATION_OK|GIT_WRITE_LOCK_OK|SHELL_INJECTED|VSCODE_SETTINGS_" \
    <<<"${doctor_output}" >/dev/null; then
    policy="PASS"
    exit_code=0
  fi
fi

echo "POLICY_MSWEA_DOCTOR_001=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
