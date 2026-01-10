#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-023-IMPL-001"

policy="FAIL"
exit_code=1

tmp_dir="$(pwd)/.tmp_lint"
cleanup() {
  rm -rf "${tmp_dir}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_agent_output_lint_v1.py; then
  mkdir -p "${tmp_dir}"
  printf 'git merge feature' > "${tmp_dir}/bad.txt"
  printf 'descriptor_id: desc-1' > "${tmp_dir}/good.txt"

  if python3 scripts/tools/mswea_agent_output_lint_v1.py --path "${tmp_dir}/bad.txt" --out-dir "${tmp_dir}" >/dev/null; then
    :
  else
    if python3 scripts/tools/mswea_agent_output_lint_v1.py --path "${tmp_dir}/good.txt" --out-dir "${tmp_dir}" >/dev/null; then
      if [[ -f "${tmp_dir}/agent_output_lint_v1.json" && -f "${tmp_dir}/agent_output_lint_v1.md" ]]; then
        policy="PASS"
        exit_code=0
      fi
    fi
  fi
fi

echo "POLICY_FACTORY_023=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
