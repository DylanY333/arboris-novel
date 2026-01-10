#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-FACTORY-015"

policy="FAIL"
exit_code=1

tmp_factory="$(pwd)/.tmp_factory"
cleanup() {
  rm -rf "${tmp_factory}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_station_pool_v1.py \
  && python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_daemon_station_pool_integration_v1.py; then
  python3 scripts/tools/mswea_factory_init_v1.py --root "${tmp_factory}"
  python3 scripts/tools/mswea_factory_register_project_v1.py \
    --factory-root "${tmp_factory}" \
    --project-id demo \
    --repo-root "${tmp_factory}/repo" \
    --git-station-root "${tmp_factory}/station" \
    --artifacts-root "${tmp_factory}/artifacts/demo" \
    --remote "bshare" \
    --default-branch "main"
  mkdir -p "${tmp_factory}/repo/scripts/tools"
  cat > "${tmp_factory}/repo/scripts/tools/mswea_factory_healthcheck_v1.py" <<'EOF'
#!/usr/bin/env python3
raise SystemExit(0)
EOF
  cat > "${tmp_factory}/repo/scripts/tools/mswea_local_exec_v1.py" <<'EOF'
#!/usr/bin/env python3
raise SystemExit(0)
EOF
  cat > "${tmp_factory}/repo/scripts/tools/mswea_weekly_report_v1.py" <<'EOF'
#!/usr/bin/env python3
raise SystemExit(0)
EOF

  python3 scripts/tools/mswea_factory_registry_migrate_v2.py --factory-root "${tmp_factory}"
  python3 scripts/tools/mswea_factory_station_pool_v1.py --factory-root "${tmp_factory}"
  if rg -n "STATIONS_TOTAL=|STATIONS_ELIGIBLE=|STATIONS_PLANNED=|PLANNER_VERSION=v1|PLAN_STATUS=PASS" \
    "${tmp_factory}/dashboards/station_plan_v1.md" >/dev/null; then
    python3 scripts/tools/mswea_factory_daemon_v1.py --factory-root "${tmp_factory}"
    planned="$(rg -n 'planned_station_keys' -m 1 "${tmp_factory}/dashboards/station_plan_v1.json" || true)"
    if [[ -n "${planned}" && -f "${tmp_factory}/dashboards/daemon_log_v1.jsonl" ]]; then
      policy="PASS"
      exit_code=0
    fi
  fi
fi

echo "POLICY_MSWEA_FACTORY_015=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
