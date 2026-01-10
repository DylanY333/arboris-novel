#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-FACTORY-018"

policy="FAIL"
exit_code=1

tmp_factory="$(pwd)/.tmp_factory"
cleanup() {
  rm -rf "${tmp_factory}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_apply_window_v2.py; then
  python3 scripts/tools/mswea_factory_init_v1.py --root "${tmp_factory}"
  python3 scripts/tools/mswea_factory_register_project_v1.py \
    --factory-root "${tmp_factory}" \
    --project-id "demo" \
    --repo-root "${tmp_factory}/repo" \
    --git-station-root "${tmp_factory}/station" \
    --artifacts-root "${tmp_factory}/artifacts/demo" \
    --remote "bshare" \
    --default-branch "main"
  if [[ -f scripts/tools/mswea_factory_registry_migrate_v2.py ]]; then
    python3 scripts/tools/mswea_factory_registry_migrate_v2.py --factory-root "${tmp_factory}"
  fi

  output_blocked="$(python3 scripts/tools/mswea_factory_apply_window_v2.py \
    --factory-root "${tmp_factory}" \
    --project-id "demo" \
    --station-allowlist "default" || true)"

  output_ready="$(APPLY_WINDOW=1 python3 scripts/tools/mswea_factory_apply_window_v2.py \
    --factory-root "${tmp_factory}" \
    --project-id "demo" \
    --station-allowlist "default" || true)"

  plan_path="${tmp_factory}/dashboards/apply_window_plan_v2.json"
  audit_path="${tmp_factory}/dashboards/apply_window_audit_v2.jsonl"

  if printf '%s' "${output_blocked}" | rg -n "PLAN_STATUS=BLOCKED" >/dev/null \
    && printf '%s' "${output_ready}" | rg -n "PLAN_STATUS=READY" >/dev/null \
    && [[ -f "${plan_path}" ]] && [[ -f "${audit_path}" ]]; then
    if rg -n "station_id" "${plan_path}" >/dev/null \
      && rg -n "station_id" "${audit_path}" >/dev/null; then
      policy="PASS"
      exit_code=0
    fi
  fi
fi

echo "POLICY_MSWEA_FACTORY_018=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
