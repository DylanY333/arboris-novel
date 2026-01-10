#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-FACTORY-014"

policy="FAIL"
exit_code=1

tmp_factory="$(pwd)/.tmp_factory"
cleanup() {
  rm -rf "${tmp_factory}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_registry_migrate_v2.py \
  && python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_healthcheck_station_v1.py; then
  python3 scripts/tools/mswea_factory_init_v1.py --root "${tmp_factory}"
  python3 scripts/tools/mswea_factory_register_project_v1.py \
    --factory-root "${tmp_factory}" \
    --project-id demo-project \
    --repo-root "${tmp_factory}/repo" \
    --git-station-root "${tmp_factory}/station" \
    --artifacts-root "${tmp_factory}/artifacts/demo-project" \
    --remote "bshare" \
    --default-branch "main"
  mkdir -p "${tmp_factory}/station/.git"
  python3 scripts/tools/mswea_factory_registry_migrate_v2.py --factory-root "${tmp_factory}"
  if python3 scripts/tools/mswea_factory_healthcheck_v1.py --factory-root "${tmp_factory}" \
    | rg -n "STATIONS_TOTAL=|STATIONS_READY=|STATIONS_BLOCKED=" >/dev/null; then
    policy="PASS"
    exit_code=0
  fi
fi

echo "POLICY_MSWEA_FACTORY_014=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
