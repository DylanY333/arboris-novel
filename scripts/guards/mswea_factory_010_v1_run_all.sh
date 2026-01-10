#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-FACTORY-010"

policy="FAIL"
exit_code=1

tmp_factory="$(pwd)/.tmp_factory"
cleanup() {
  rm -rf "${tmp_factory}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_apply_window_v1.py; then
  python3 scripts/tools/mswea_factory_init_v1.py --root "${tmp_factory}"
  python3 scripts/tools/mswea_factory_register_project_v1.py \
    --factory-root "${tmp_factory}" \
    --project-id demo-project \
    --repo-root "${tmp_factory}/repo" \
    --git-station-root "${tmp_factory}/station" \
    --artifacts-root "${tmp_factory}/artifacts/demo-project" \
    --remote "bshare" \
    --default-branch "main"
  mkdir -p "${tmp_factory}/artifacts/demo-project/mswea/local_exec/inbox"

  python3 scripts/tools/mswea_factory_apply_window_v1.py \
    --factory-root "${tmp_factory}" \
    --project-id demo-project \
    --allowlist demo-project >/dev/null
  if rg -n "BLOCKED" "${tmp_factory}/dashboards/apply_window_plan_v1.json" >/dev/null; then
    APPLY_WINDOW=1 python3 scripts/tools/mswea_factory_apply_window_v1.py \
      --factory-root "${tmp_factory}" \
      --project-id demo-project \
      --allowlist demo-project >/dev/null
    if rg -n "READY" "${tmp_factory}/dashboards/apply_window_plan_v1.json" >/dev/null; then
      if [[ -f "${tmp_factory}/dashboards/apply_window_audit_v1.jsonl" ]]; then
        policy="PASS"
        exit_code=0
      fi
    fi
  fi
fi

echo "POLICY_MSWEA_FACTORY_010=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
