#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-FACTORY-009"

policy="FAIL"
exit_code=1

tmp_factory="$(pwd)/.tmp_factory"
cleanup() {
  rm -rf "${tmp_factory}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_decision_inbox_v1.py; then
  python3 scripts/tools/mswea_factory_init_v1.py --root "${tmp_factory}"
  python3 scripts/tools/mswea_factory_register_project_v1.py \
    --factory-root "${tmp_factory}" \
    --project-id demo-1 \
    --repo-root "${tmp_factory}/repo1" \
    --git-station-root "${tmp_factory}/station1" \
    --artifacts-root "${tmp_factory}/artifacts/demo-1" \
    --remote "bshare" \
    --default-branch "main"
  python3 scripts/tools/mswea_factory_register_project_v1.py \
    --factory-root "${tmp_factory}" \
    --project-id demo-2 \
    --repo-root "${tmp_factory}/repo2" \
    --git-station-root "${tmp_factory}/station2" \
    --artifacts-root "${tmp_factory}/artifacts/demo-2" \
    --remote "bshare" \
    --default-branch "main"
  mkdir -p "${tmp_factory}/dashboards"
  cat > "${tmp_factory}/dashboards/factory_status_v1.md" <<'EOF'
# Factory Status v1

Project        Status     Reason
demo-1         BLOCKED    GOV_PREFLIGHT_FAIL
demo-2         READY      OK
EOF
  mkdir -p "${tmp_factory}/artifacts/demo-2/mswea/local_exec/failed"
  echo "fail" > "${tmp_factory}/artifacts/demo-2/mswea/local_exec/failed/job.json"
  python3 scripts/tools/mswea_factory_decision_inbox_v1.py --factory-root "${tmp_factory}"
  if rg -n "DECISIONS_TOTAL|DECISIONS_BLOCKED|DECISIONS_FAIL|DECISIONS_POLICY_REQUIRED" \
    "${tmp_factory}/dashboards/decision_inbox_v1.md" >/dev/null; then
    if [[ -f "${tmp_factory}/dashboards/decision_inbox_v1.json" ]]; then
      policy="PASS"
      exit_code=0
    fi
  fi
fi

echo "POLICY_MSWEA_FACTORY_009=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
