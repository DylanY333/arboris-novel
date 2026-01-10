#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-FACTORY-007"

policy="FAIL"
exit_code=1

tmp_factory="$(pwd)/.tmp_factory"
cleanup() {
  rm -rf "${tmp_factory}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_janitor_v1.py; then
  python3 scripts/tools/mswea_factory_init_v1.py --root "${tmp_factory}"
  if python3 scripts/tools/mswea_factory_janitor_v1.py --factory-root "${tmp_factory}" \
    | rg -n "FACTORY_ROOT=|JANITOR_MODE=PRINT_ONLY|RETENTION_DAYS=90|CANDIDATES=|DELETED=" >/dev/null; then
    report_md="${tmp_factory}/dashboards/janitor_report_v1.md"
    report_json="${tmp_factory}/dashboards/janitor_report_v1.json"
    if [[ -f "${report_md}" && -f "${report_json}" ]]; then
      policy="PASS"
      exit_code=0
    fi
  fi
fi

echo "POLICY_MSWEA_FACTORY_007=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
