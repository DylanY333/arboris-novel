#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-025-IMPL-001"

policy="FAIL"
exit_code=1

tmp_factory="$(pwd)/.tmp_factory"
cleanup() {
  rm -rf "${tmp_factory}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_approval_packet_v1.py; then
  mkdir -p "${tmp_factory}"
  output_render="$(python3 scripts/tools/mswea_factory_approval_packet_render_v1.py \
    --factory-root "${tmp_factory}" \
    --task-id "FACTORY-025" \
    --descriptor-id "desc-1" \
    --risk-level "low" \
    --summary "Review descriptor")"
  packet_path="${tmp_factory}/dashboards/approvals/FACTORY-025-desc-1.json"

  output_read="$(python3 scripts/tools/mswea_factory_approval_packet_read_v1.py --packet "${packet_path}")"

  if printf '%s' "${output_read}" | rg -n "APPROVAL_STATUS=DEFERRED" >/dev/null \
    && [[ -f "${packet_path}" ]]; then
    policy="PASS"
    exit_code=0
  fi
fi

echo "POLICY_FACTORY_025=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
