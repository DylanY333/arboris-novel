#!/usr/bin/env bash
set -euo pipefail

TASK_ID="FACTORY-082-GOV-001"
POLICY_ID="POLICY_FACTORY_082_GOV_001"

taskcard_path="${1:-}"
diff_path="${2:-}"

status="PASS"
scope_begin_count=0
scope_end_count=0
allowed_count=0
diff_path_count=0
out_of_scope_count=0

if [[ -z "$taskcard_path" || ! -f "$taskcard_path" ]]; then
  status="FAIL"
fi
if [[ -z "$diff_path" || ! -f "$diff_path" ]]; then
  status="FAIL"
fi

trim_line() { echo "$1" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//'; }

allowed_list=""
if [[ "$status" == "PASS" ]]; then
  in_scope=0
  while IFS= read -r raw_line; do
    if [[ "$raw_line" == "SCOPE_LOCK_BEGIN" ]]; then
      scope_begin_count=$((scope_begin_count + 1))
      in_scope=1
      continue
    fi
    if [[ "$raw_line" == "SCOPE_LOCK_END" ]]; then
      scope_end_count=$((scope_end_count + 1))
      in_scope=0
      continue
    fi
    if [[ "$in_scope" -eq 1 ]]; then
      line="$(trim_line "$raw_line")"
      [[ -z "$line" ]] && continue
      [[ "$line" == \#* ]] && continue
      [[ "$line" != */* ]] && continue
      allowed_list="${allowed_list}${line}"$'\n'
    fi
  done < "$taskcard_path"

  # token must appear exactly once each
  if [[ "$scope_begin_count" -ne 1 || "$scope_end_count" -ne 1 ]]; then
    status="FAIL"
  fi

  # unique allowed
  allowed_list="$(printf "%s" "$allowed_list" | sed '/^$/d' | sort -u)"
  allowed_count="$(printf "%s" "$allowed_list" | sed '/^$/d' | wc -l | tr -d ' ')"
fi

if [[ "$status" == "PASS" ]]; then
  diff_paths="$(
    awk '
      /^diff --git a\// {
        a=$3; b=$4;
        sub(/^a\//,"",a); sub(/^b\//,"",b);
        if (a != "/dev/null") print a;
        if (b != "/dev/null") print b;
      }
    ' "$diff_path" | sort -u
  )"

  while IFS= read -r path; do
    [[ -z "$path" ]] && continue
    diff_path_count=$((diff_path_count + 1))
    if ! printf "%s\n" "$allowed_list" | grep -Fxq "$path"; then
      echo "OUT_OF_SCOPE_PATH=$path"
      out_of_scope_count=$((out_of_scope_count + 1))
    fi
  done <<EOF
$diff_paths
EOF
fi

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
