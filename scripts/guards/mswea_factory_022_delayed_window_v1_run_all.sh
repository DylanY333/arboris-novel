#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-022-IMPL-001"

policy="FAIL"
exit_code=1

tmp_factory="$(pwd)/.tmp_factory"
cleanup() {
  rm -rf "${tmp_factory}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_delayed_apply_window_v1.py; then
  python3 scripts/tools/mswea_factory_init_v1.py --root "${tmp_factory}"
  output="$(python3 scripts/tools/mswea_factory_delayed_apply_window_v1.py \
    --factory-root "${tmp_factory}" \
    --target-id "demo" \
    --window-start "2000-01-01T00:00:00" \
    --window-end "2999-01-01T00:00:00" \
    --timezone "UTC")"

  plan_path="${tmp_factory}/dashboards/delayed_apply_window_plan_v1.json"
  if printf '%s' "${output}" | rg -n "DELAYED_WINDOW_VERSION=v1|WINDOW_STATUS=OPEN|PLAN_STATUS=READY" >/dev/null; then
    if [[ -f "${plan_path}" ]]; then
      policy="PASS"
      exit_code=0
    fi
  fi
fi

echo "POLICY_FACTORY_022=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
