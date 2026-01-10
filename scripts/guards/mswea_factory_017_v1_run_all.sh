#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-FACTORY-017"

policy="FAIL"
exit_code=1

tmp_factory="$(pwd)/.tmp_factory"
tmp_repo="$(pwd)/.tmp_repo"
cleanup() {
  rm -rf "${tmp_factory}" "${tmp_repo}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_bootstrap_wizard_v1.py; then
  python3 scripts/tools/mswea_factory_init_v1.py --root "${tmp_factory}"
  mkdir -p "${tmp_repo}/scripts/tools"
  for script in mswea_factory_healthcheck_v1.py mswea_factory_dashboard_v2.py mswea_factory_decision_inbox_v1.py mswea_factory_decision_router_v1.py; do
    cat > "${tmp_repo}/scripts/tools/${script}" <<'SCRIPT'
#!/usr/bin/env python3
raise SystemExit(0)
SCRIPT
  done
  output="$(python3 scripts/tools/mswea_factory_bootstrap_wizard_v1.py \
    --factory-root "${tmp_factory}" \
    --project-id "demo" \
    --repo-root "${tmp_repo}" \
    --artifacts-root "${tmp_factory}/artifacts/demo" \
    --remote "bshare" \
    --default-branch "main" \
    --station-root "${tmp_factory}/station" \
    --non-interactive || true)"
  if printf '%s' "${output}" | rg -n "FACTORY_ROOT=|WIZARD_MODE=NON_INTERACTIVE|PROJECT_ID=demo|STATIONS_COUNT=1|BOOTSTRAP_RESULT=PASS" >/dev/null; then
    if rg -n "project_id" "${tmp_factory}/registry.json" | rg -n "demo" >/dev/null; then
      policy="PASS"
      exit_code=0
    fi
  fi
fi

echo "POLICY_MSWEA_FACTORY_017=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
