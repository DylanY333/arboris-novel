#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-FACTORY-013"

policy="FAIL"
exit_code=1

tmp_factory="$(pwd)/.tmp_factory"
cleanup() {
  rm -rf "${tmp_factory}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_decision_router_v1.py; then
  python3 scripts/tools/mswea_factory_init_v1.py --root "${tmp_factory}"
  python3 scripts/tools/mswea_factory_register_project_v1.py \
    --factory-root "${tmp_factory}" \
    --project-id demo-1 \
    --repo-root "${tmp_factory}/repo1" \
    --git-station-root "${tmp_factory}/station1" \
    --artifacts-root "${tmp_factory}/artifacts/demo-1" \
    --remote "bshare" \
    --default-branch "main"
  mkdir -p "${tmp_factory}/dashboards"
  cat > "${tmp_factory}/dashboards/decision_inbox_v1.json" <<'EOF'
{
  "items": [
    {"project_id": "demo-1", "severity": "BLOCKED", "reason": "GIT_WRITE_LOCK"}
  ]
}
EOF
  cat > "${tmp_factory}/dashboards/decision_inbox_actions_v1.json" <<'EOF'
{
  "items": [
    {"project_id": "demo-1", "TEMPLATE_RUN_APPLY": "APPLY_WINDOW=1 ..."}
  ]
}
EOF
  python3 scripts/tools/mswea_factory_decision_router_v1.py --factory-root "${tmp_factory}"
  if rg -n "Top 3 Today|SUGGEST_ONLY=1|AUTO_FIX_SUGGEST|APPLY_WINDOW_REQUIRED" \
    "${tmp_factory}/dashboards/decision_router_v1.md" >/dev/null; then
    policy="PASS"
    exit_code=0
  fi
fi

echo "POLICY_MSWEA_FACTORY_013=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
