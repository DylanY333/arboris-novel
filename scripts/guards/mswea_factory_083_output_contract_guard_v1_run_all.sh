#!/usr/bin/env bash
set -euo pipefail

TASK_ID="FACTORY-083-GOV-001"
POLICY_ID="POLICY_FACTORY_083_GOV_001"

output_path="${1:-}"

has_file_list=0
has_diff=0
has_oob_plan=0
saw_file_list_header=0
saw_diff_header=0
saw_oob_header=0
file_list_has_path=0
diff_has_line=0
oob_has_line=0
status="PASS"

if [[ -z "$output_path" || ! -f "$output_path" ]]; then
  status="FAIL"
else
  section=""
  while IFS= read -r line; do
    if [[ "$line" == "File path list" || "$line" == "1) File path list" ]]; then
      section="file_list"
      saw_file_list_header=1
      continue
    fi
    if [[ "$line" == "Unified diffs" || "$line" == "2) Unified diffs" ]]; then
      section="diffs"
      saw_diff_header=1
      continue
    fi
    if [[ "$line" == "Out-of-band execution plan" || "$line" == "3) Out-of-band execution plan" ]]; then
      section="oob"
      saw_oob_header=1
      continue
    fi
    if [[ "$section" == "file_list" ]]; then
      if [[ "$line" =~ ^[A-Za-z0-9._-]+/[^[:space:]]+$ ]]; then
        file_list_has_path=1
      fi
    elif [[ "$section" == "diffs" ]]; then
      if [[ "$line" == diff\ --git\ a/* ]]; then
        diff_has_line=1
      fi
    elif [[ "$section" == "oob" ]]; then
      if [[ "$line" == ./scripts/guards/* ]]; then
        oob_has_line=1
      fi
    fi
  done < "$output_path"

  if [[ "$saw_file_list_header" -eq 1 && "$file_list_has_path" -eq 1 ]]; then
    has_file_list=1
  fi
  if [[ "$saw_diff_header" -eq 1 && "$diff_has_line" -eq 1 ]]; then
    has_diff=1
  fi
  if [[ "$saw_oob_header" -eq 1 && "$oob_has_line" -eq 1 ]]; then
    has_oob_plan=1
  fi
fi

echo "TASK_ID=$TASK_ID"
echo "HAS_FILE_LIST=$has_file_list"
echo "HAS_DIFF=$has_diff"
echo "HAS_OOB_PLAN=$has_oob_plan"

if [[ "$status" == "PASS" && "$has_file_list" -eq 1 && "$has_diff" -eq 1 && "$has_oob_plan" -eq 1 ]]; then
  echo "$POLICY_ID=PASS"
  exit 0
fi

echo "$POLICY_ID=FAIL"
exit 1
