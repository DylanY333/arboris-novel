#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh
source scripts/tools/ns_path_roots_v1.sh

echo "TASK_ID=FACTORY-049-IMPL-001"

policy="FAIL"
exit_code=1

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_make_patch_and_ready_v1.py; then
  tmp_factory="$(pwd)/.tmp_factory_049"
  tmp_repo="$(pwd)/.tmp_repo_049"
  rm -rf "${tmp_factory}" "${tmp_repo}"
  mkdir -p "${tmp_factory}" "${tmp_repo}"

  git -C "${tmp_repo}" init >/dev/null
  printf 'hello\n' > "${tmp_repo}/sample.txt"
  git -C "${tmp_repo}" add sample.txt >/dev/null
  git -C "${tmp_repo}" commit -m "init" >/dev/null

  python3 scripts/tools/mswea_factory_make_patch_and_ready_v1.py \
    --task-id "FACTORY-049-IMPL-001" \
    --factory-root "${tmp_factory}" \
    --commit-message "dry-run" \
    --guards "./scripts/guards/mswea_gov_preflight_entry_v1_run_all.sh" \
    --guards "./scripts/guards/mswea_factory_049_impl_001_v1_run_all.sh" \
    --add-files "sample.txt" \
    --dry-run \
    --repo "arboris-novel-v1.1.0-enhanced" \
    --git-station-root "${GIT_STATION_ROOT}" \
    --source-branch "task/next" \
    --merge-chain "ci/finalized,main" \
    >/dev/null

  patch_path="${tmp_factory}/artifacts/patches/FACTORY-049-IMPL-001/FACTORY-049-IMPL-001.cached.patch"
  ready_path="${tmp_factory}/decision_inbox/seal_requests/FACTORY-049-IMPL-001.ready.json"
  if [ -f "${patch_path}" ] && [ -f "${ready_path}" ]; then
    if rg -n "factory_seal_request_v1|request_id|git_station_root|merge_chain" "${ready_path}" >/dev/null; then
      if printf '%s' "${ready_path}" | rg -n "decision_inbox/seal_requests" >/dev/null; then
        policy="PASS"
        exit_code=0
      fi
    fi
  fi
fi

echo "POLICY_FACTORY_049_IMPL_001=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
