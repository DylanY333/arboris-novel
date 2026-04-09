#!/usr/bin/env bash
# W3 loop daemon LaunchAgent smoke test.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
INSTALL="${ROOT}/scripts/tools/launchd/w3_loop_daemon_install_v1.sh"
UNINSTALL="${ROOT}/scripts/tools/launchd/w3_loop_daemon_uninstall_v1.sh"
STDOUT_LOG="${ROOT}/artifacts/w3_loop/daemon_stdout.log"
STDERR_LOG="${ROOT}/artifacts/w3_loop/daemon_stderr.log"

fail() {
  echo "RESULT=FAIL reason=$1" >&2
  exit 1
}

if [[ -n "$(git -C "${ROOT}" status --porcelain)" ]]; then
  fail "repo_dirty_before"
fi

bash "${INSTALL}"

if ! launchctl print "gui/$(id -u)/mswea.w3.loop.daemon.v1" | rg -q "state = running"; then
  bash "${UNINSTALL}"
  fail "state_not_running"
fi

found=0
for _ in $(seq 1 20); do
  if [[ -s "${STDOUT_LOG}" || -s "${STDERR_LOG}" ]]; then
    found=1
    break
  fi
  sleep 1
done

bash "${UNINSTALL}"

if [[ ${found} -ne 1 ]]; then
  fail "logs_not_found"
fi

if [[ -n "$(git -C "${ROOT}" status --porcelain)" ]]; then
  fail "repo_dirty_after"
fi

echo "RESULT=PASS"
