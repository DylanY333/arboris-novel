#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-FACTORY-008"

policy="FAIL"
exit_code=1

tmp_factory="$(pwd)/.tmp_factory"
cleanup() {
  rm -rf "${tmp_factory}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_daemon_v1.py; then
  python3 scripts/tools/mswea_factory_init_v1.py --root "${tmp_factory}"
  python3 scripts/tools/mswea_factory_register_project_v1.py \
    --factory-root "${tmp_factory}" \
    --project-id demo-project \
    --repo-root "${tmp_factory}/repo" \
    --git-station-root "${tmp_factory}/station" \
    --artifacts-root "${tmp_factory}/artifacts/demo-project" \
    --remote "bshare" \
    --default-branch "main"
  mkdir -p "${tmp_factory}/repo"
  if python3 scripts/tools/mswea_factory_daemon_v1.py --factory-root "${tmp_factory}" \
    | rg -n "DAEMON_MODE=ONESHOT|INTERVAL_SECONDS=|PROJECTS_TOTAL=|PROJECTS_ACTIVE=|CYCLE_RESULT=" >/dev/null; then
    if [[ -f "${tmp_factory}/dashboards/daemon_log_v1.jsonl" ]]; then
      policy="PASS"
      exit_code=0
    fi
  fi
fi

echo "POLICY_MSWEA_FACTORY_008=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
