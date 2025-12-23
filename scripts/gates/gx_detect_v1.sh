#!/usr/bin/env bash
set -euo pipefail
source scripts/gates/_gx_lib_v1.sh
must_on_main_and_clean

scripts=(
  scripts/gates/gx_01_git_fs_lock_v1.sh
  scripts/gates/gx_02_shell_mismatch_v1.sh
  scripts/gates/gx_03_tooling_missing_v1.sh
  scripts/gates/gx_04_repo_policy_drift_v1.sh
  scripts/gates/gx_05_pytest_pollution_v1.sh
)

for s in "${scripts[@]}"; do
  if [[ ! -x "$s" ]]; then
    emit4 "GX-03" "Human(Environment)" "Missing or non-executable GX script: $s" "EnvFix"
    exit 1
  fi
  set +e
  out="$(bash "$s" 2>&1)"
  rc=$?
  set -e
  if [[ $rc -eq 1 ]]; then
    # Should already be 4 lines from the GX script
    echo "$out"
    exit 1
  fi
done

echo "OK: no GX issues detected"
exit 0
