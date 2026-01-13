#!/usr/bin/env bash
set -euo pipefail

TASK_ID="FACTORY-082-GOV-001"
POLICY_ID="POLICY_FACTORY_082_GOV_001"

taskcard_path="${1:-}"
diff_path="${2:-}"

allowed_count=0
diff_path_count=0
out_of_scope_count=0
scope_begin_count=0
scope_end_count=0
status="PASS"

declare -A allowed_paths=()
declare -A seen_diff_paths=()
diff_paths=()

trim_line() {
  echo "$1" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//'
}

if [[ -z "$taskcard_path" || ! -f "$taskcard_path" ]]; then
  status="FAIL"
fi

if [[ -z "$diff_path" || ! -f "$diff_path" ]]; then
  status="FAIL"
fi

if [[ "$status" == "PASS" ]]; then
  in_scope=0
  scope_block_closed=0
  while IFS= read -r raw_line; do
    if [[ "$raw_line" == "SCOPE_LOCK_BEGIN" ]]; then
      scope_begin_count=$((scope_begin_count + 1))
      if [[ "$scope_block_closed" -eq 0 ]]; then
        in_scope=1
      fi
      continue
    fi
    if [[ "$raw_line" == "SCOPE_LOCK_END" ]]; then
      scope_end_count=$((scope_end_count + 1))
      if [[ "$scope_block_closed" -eq 0 ]]; then
        in_scope=0
        scope_block_closed=1
      fi
      continue
    fi
    if [[ "$in_scope" -eq 1 ]]; then
      line="$(trim_line "$raw_line")"
      if [[ -z "$line" || "$line" == \#* ]]; then
        continue
      fi
      if [[ "$line" != */* ]]; then
        continue
      fi
      if [[ -z "${allowed_paths[$line]+x}" ]]; then
        allowed_paths["$line"]=1
        allowed_count=$((allowed_count + 1))
      fi
    fi
  done < "$taskcard_path"

  while IFS= read -r line; do
    if [[ "$line" == diff\ --git\ a/*\ b/* ]]; then
      a_path="${line#diff --git a/}"
      a_path="${a_path%% b/*}"

      if [[ "$a_path" != "/dev/null" && -z "${seen_diff_paths[$a_path]+x}" ]]; then
        seen_diff_paths["$a_path"]=1
        diff_paths+=("$a_path")
      fi
    fi
  done < "$diff_path"
  if [[ "$scope_begin_count" -ne 1 || "$scope_end_count" -ne 1 ]]; then
    status="FAIL"
  fi
fi

for path in "${diff_paths[@]}"; do
  diff_path_count=$((diff_path_count + 1))
  if [[ -z "${allowed_paths[$path]+x}" ]]; then
    echo "OUT_OF_SCOPE_PATH=$path"
    out_of_scope_count=$((out_of_scope_count + 1))
  fi
done

echo "TASK_ID=$TASK_ID"
echo "ALLOWED_COUNT=$allowed_count"
echo "DIFF_PATH_COUNT=$diff_path_count"
echo "OUT_OF_SCOPE_COUNT=$out_of_scope_count"

if [[ "$status" == "PASS" && "$out_of_scope_count" -eq 0 ]]; then
  echo "$POLICY_ID=PASS"
  exit 0
fi

echo "$POLICY_ID=FAIL"
exit 1
