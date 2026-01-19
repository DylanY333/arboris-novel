#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-039A-IMPL-001"

policy="FAIL"
exit_code=1

tmp_factory="$(pwd)/.tmp_factory_039a"
cleanup() {
  rm -rf "${tmp_factory}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_daemon_launchagent_gen_v1.py \
  && python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_daemon_tmux_cmd_v1.py; then
  mkdir -p "${tmp_factory}"
  output_launchagent="$(FACTORY_ROOT="${tmp_factory}" GIT_STATION_ROOT="/tmp/git-station" \
    python3 scripts/tools/mswea_factory_daemon_launchagent_gen_v1.py)"
  if printf '%s' "${output_launchagent}" | rg -n "PRINT_ONLY=1|PLIST_NAME=mswea.factory.daemon.v1.plist|EXEC_CMD=" >/dev/null; then
    output_tmux="$(FACTORY_ROOT="${tmp_factory}" DAEMON_INTERVAL_SECONDS="120" \
      python3 scripts/tools/mswea_factory_daemon_tmux_cmd_v1.py)"
    if printf '%s' "${output_tmux}" | rg -n "TMUX_START_CMD=tmux new-session|INTERVAL_SECONDS=120" >/dev/null; then
      policy="PASS"
      exit_code=0
    fi
  fi
fi

echo "POLICY_FACTORY_039A_IMPL_001=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
