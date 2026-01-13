#!/usr/bin/env bash
set -euo pipefail

TASK_ID="FACTORY-081-GOV-001"
POLICY_ID="POLICY_FACTORY_081_GOV_001"

diff_path="${1:-}"

forbidden_count=0
status="PASS"

is_forbidden() {
  local path="$1"
  case "$path" in
    decision_inbox/*) return 0 ;;
    decision_outbox/*) return 0 ;;
    seal_requests/*) return 0 ;;
    *.ready.json) return 0 ;;
    *) return 1 ;;
  esac
}

declare -A seen_paths=()
paths=()

if [[ -z "$diff_path" || ! -f "$diff_path" ]]; then
  status="FAIL"
else
  while IFS= read -r line; do
    if [[ "$line" == diff\ --git\ a/*\ b/* ]]; then
      a_path="${line#diff --git a/}"
      a_path="${a_path%% b/*}"

      if [[ "$a_path" != "/dev/null" && -z "${seen_paths[$a_path]+x}" ]]; then
        seen_paths["$a_path"]=1
        paths+=("$a_path")
      fi
    fi
  done < "$diff_path"
fi

for path in "${paths[@]}"; do
  if is_forbidden "$path"; then
    echo "FORBIDDEN_PATH=$path"
    forbidden_count=$((forbidden_count + 1))
  fi
done

echo "TASK_ID=$TASK_ID"
echo "FORBIDDEN_COUNT=$forbidden_count"

if [[ "$status" == "PASS" && "$forbidden_count" -eq 0 ]]; then
  echo "$POLICY_ID=PASS"
  exit 0
fi

echo "$POLICY_ID=FAIL"
exit 1
