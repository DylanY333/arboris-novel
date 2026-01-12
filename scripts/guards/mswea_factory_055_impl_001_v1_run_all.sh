#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-055-IMPL-001"

policy="FAIL"
exit_code=1

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_seal_worker_v1.py; then
  tmp_factory="$(pwd)/.tmp_factory_055"
  rm -rf "${tmp_factory}"
  mkdir -p "${tmp_factory}/decision_inbox/seal_requests"

  cat > "${tmp_factory}/decision_inbox/seal_requests/FACTORY-055-IMPL-001.ready.json" <<'JSON'
{
  "schema": "factory_seal_request_v1",
  "request_id": "FACTORY-055-IMPL-001",
  "repo": "arboris-novel-v1.1.0-enhanced",
  "git_station_root": "/tmp/gitstation",
  "source_branch": "task/next",
  "merge_chain": ["ci/finalized", "main"],
  "guards": [
    "./scripts/guards/mswea_gov_preflight_entry_v1_run_all.sh",
    "./scripts/guards/mswea_factory_055_impl_001_v1_run_all.sh"
  ]
}
JSON

  output="$(python3 scripts/tools/mswea_factory_seal_worker_v1.py --factory-root "${tmp_factory}" --dry-run)"
  if printf '%s' "${output}" | rg -n "SEAL_WORKER_MODE=DRY_RUN|READY_COUNT=1|IDEMPOTENCY_KEY=request_id|DOCTOR_STEP=INVOKED|PATCH_POLICY_STEP=INVOKED|PATCH_APPLY_STEP=SKIPPED_DRY_RUN|GUARDS_STEP=SKIPPED_DRY_RUN|SEAL_CHAIN_STEP=SKIPPED_DRY_RUN" >/dev/null; then
    policy="PASS"
    exit_code=0
  fi
fi

echo "POLICY_FACTORY_055_IMPL_001=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
