#!/usr/bin/env bash
set -euo pipefail

TASK_ID="FACTORY-084-GOV-001"
POLICY_ID="POLICY_FACTORY_084_GOV_001"

taskcard_path="${1:-}"
diff_path="${2:-}"

mode_found=""
registry_path_count=0
non_registry_path_count=0
status="PASS"

declare -A seen_paths=()
paths=()

if [[ -z "$taskcard_path" || ! -f "$taskcard_path" ]]; then
  status="FAIL"
fi

if [[ -z "$diff_path" || ! -f "$diff_path" ]]; then
  status="FAIL"
fi

if [[ "$status" == "PASS" ]]; then
  header_block="$(
    awk '
      $0 == "TASKCARD_HEADER_BEGIN" { in_header = 1; next }
      $0 == "TASKCARD_HEADER_END" { in_header = 0; exit }
      in_header { print }
    ' "$taskcard_path"
  )"

  mode_lines="$(printf "%s\n" "$header_block" | grep -E '^MODE=' || true)"
  mode_count="$(printf "%s\n" "$mode_lines" | grep -c '^MODE=' || true)"

  if [[ "$mode_count" -eq 1 ]]; then
    mode_found="$(printf "%s\n" "$mode_lines" | head -n 1 | sed 's/^MODE=//')"
    case "$mode_found" in
      TASKCARD_EXEC_IMPL|TASKCARD_EXEC_GOV_SSOT|REGISTRY_INGEST_PLAN) ;;
      *) status="FAIL" ;;
    esac
  else
    status="FAIL"
  fi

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
  if [[ "$path" == task_registry/* ]]; then
    registry_path_count=$((registry_path_count + 1))
  else
    non_registry_path_count=$((non_registry_path_count + 1))
  fi
done

echo "TASK_ID=$TASK_ID"
echo "MODE_FOUND=$mode_found"
echo "REGISTRY_PATH_COUNT=$registry_path_count"
echo "NON_REGISTRY_PATH_COUNT=$non_registry_path_count"

if [[ "$status" == "PASS" ]]; then
  if [[ "$mode_found" == "REGISTRY_INGEST_PLAN" ]]; then
    if [[ "$non_registry_path_count" -eq 0 ]]; then
      echo "$POLICY_ID=PASS"
      exit 0
    fi
  else
    if [[ "$registry_path_count" -eq 0 ]]; then
      echo "$POLICY_ID=PASS"
      exit 0
    fi
  fi
fi

echo "$POLICY_ID=FAIL"
exit 1
