#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

TASK_ID="MSWEA-GOV-REPO-BRANCH-VAL-003"
POLICY_KEY="POLICY_MSWEA_GOV_REPO_BRANCH_VAL_003"
PREAMBLE_LINE="source scripts/guards/_lib/mswea_guard_preamble_v1.sh"
HEAD_LINES=40

pass() {
  echo "${POLICY_KEY}=PASS"
  echo "exit=0"
  exit 0
}

fail() {
  echo "${POLICY_KEY}=FAIL"
  echo "exit=1"
  exit 1
}

echo "TASK_ID=${TASK_ID}"

missing=()
while IFS= read -r guard_path; do
  if [ -z "${guard_path}" ]; then
    continue
  fi
  if ! head -n "${HEAD_LINES}" "${guard_path}" | rg -nF "${PREAMBLE_LINE}" >/dev/null; then
    missing+=("${guard_path}")
  fi
done < <(find scripts/guards -maxdepth 1 -type f -name "ns_gov_*.sh" | sort)

if [ "${#missing[@]}" -ne 0 ]; then
  printf "MISSING_PREAMBLE_FILES=%d\n" "${#missing[@]}"
  for guard_path in "${missing[@]}"; do
    echo "${guard_path}"
  done
  fail
fi

pass
