#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-024-IMPL-001"

policy="FAIL"
exit_code=1

tmp_factory="$(pwd)/.tmp_factory"
cleanup() {
  rm -rf "${tmp_factory}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_agent_metrics_v1.py; then
  python3 scripts/tools/mswea_factory_init_v1.py --root "${tmp_factory}"
  mkdir -p "${tmp_factory}/artifacts/agent_inbox_v1/entries"
  printf '{}' > "${tmp_factory}/artifacts/agent_inbox_v1/entries/entry.json"
  mkdir -p "${tmp_factory}/dashboards/approvals"
  printf '{"schema_version":"agent_output_lint_v1","matches":[]}' > "${tmp_factory}/dashboards/agent_output_lint_v1.json"
  printf '{"status":"APPROVED"}' > "${tmp_factory}/dashboards/approvals/approval.json"
  printf '{"status":"READY"}' > "${tmp_factory}/dashboards/apply_window_plan_v2.json"

  output="$(python3 scripts/tools/mswea_factory_agent_metrics_v1.py --factory-root "${tmp_factory}")"
  if printf '%s' "${output}" | rg -n "DESCRIPTORS_TOTAL=1|LINT_FAIL_RATE=0|APPROVAL_RATE=1|APPLY_READY_COUNT=1" >/dev/null; then
    if [[ -f "${tmp_factory}/dashboards/agent_metrics_v1.json" && -f "${tmp_factory}/dashboards/agent_metrics_v1.md" ]]; then
      policy="PASS"
      exit_code=0
    fi
  fi
fi

echo "POLICY_FACTORY_024=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
