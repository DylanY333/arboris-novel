#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-FACTORY-006"

policy="FAIL"
exit_code=1

tmp_factory="$(pwd)/.tmp_factory"
cleanup() {
  rm -rf "${tmp_factory}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_dashboard_v2.py; then
  python3 scripts/tools/mswea_factory_init_v1.py --root "${tmp_factory}"
  python3 scripts/tools/mswea_factory_healthcheck_v1.py --factory-root "${tmp_factory}"
  python3 scripts/tools/mswea_factory_dashboard_v2.py --factory-root "${tmp_factory}"
  if rg -n "Factory Dashboard v2|Next READY Top 5|BLOCKED" \
    "${tmp_factory}/dashboards/factory_dashboard_v2.md" >/dev/null; then
    policy="PASS"
    exit_code=0
  fi
fi

echo "POLICY_MSWEA_FACTORY_006=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
