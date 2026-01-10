#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-019-IMPL-001"

policy="FAIL"
exit_code=1

tmp_dir="$(pwd)/.tmp_boundary"
cleanup() {
  rm -rf "${tmp_dir}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_agent_boundary_check_v1.py; then
  mkdir -p "${tmp_dir}"
  printf 'git merge feature' > "${tmp_dir}/bad.txt"
  printf 'descriptor only' > "${tmp_dir}/good.txt"

  if python3 scripts/tools/mswea_agent_boundary_check_v1.py --path "${tmp_dir}/bad.txt" >/dev/null; then
    :
  else
    if python3 scripts/tools/mswea_agent_boundary_check_v1.py --path "${tmp_dir}/good.txt" >/dev/null; then
      policy="PASS"
      exit_code=0
    fi
  fi
fi

echo "POLICY_FACTORY_019=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
