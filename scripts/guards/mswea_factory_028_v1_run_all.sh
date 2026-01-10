#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-028-IMPL-001"

policy="FAIL"
exit_code=1

tmp_factory="$(pwd)/.tmp_factory"
cleanup() {
  rm -rf "${tmp_factory}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_trend_miner_v1.py; then
  mkdir -p "${tmp_factory}"
  cat > "${tmp_factory}/roadmap_snapshot_v1.json" <<'JSON'
{
  "tasks": [
    {
      "task_id": "FACTORY-021",
      "status": "BLOCKED",
      "blocked_reason": "Approval Packet",
      "blocked_since": "2024-01-01T00:00:00+00:00"
    }
  ]
}
JSON
  cat > "${tmp_factory}/task_ledger_v1.json" <<'JSON'
[
  {"task_id": "X", "event": "FAIL", "reason": "mswea_git_write_impl_001"},
  {"task_id": "Y", "guard": "mswea_git_write_impl_001"}
]
JSON
  output="$(python3 scripts/tools/mswea_factory_trend_miner_v1.py \
    --factory-root "${tmp_factory}" \
    --now-iso "2024-02-01T00:00:00+00:00" \
    --blocked-days 7)"
  md_path="${tmp_factory}/dashboards/factory_trends_v1.md"
  if printf '%s' "${output}" | rg -n "TRENDS_VERSION=v1" >/dev/null; then
    if [[ -f "${md_path}" ]]; then
      if rg -n "## Top 3 Governance Improvements" "${md_path}" >/dev/null; then
        policy="PASS"
        exit_code=0
      fi
    fi
  fi
fi

echo "POLICY_FACTORY_028=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
