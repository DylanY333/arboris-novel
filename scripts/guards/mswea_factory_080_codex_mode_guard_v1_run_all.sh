#!/usr/bin/env bash
set -euo pipefail

TASK_ID="FACTORY-080-GOV-001"
POLICY_ID="POLICY_FACTORY_080_GOV_001"

taskcard_path="${1:-}"

mode_found=""
mode_count=0
header_begin_count=0
header_end_count=0
status="PASS"

if [[ -z "$taskcard_path" || ! -f "$taskcard_path" ]]; then
  status="FAIL"
else
  header_begin_count="$(grep -c '^TASKCARD_HEADER_BEGIN$' "$taskcard_path" || true)"
  header_end_count="$(grep -c '^TASKCARD_HEADER_END$' "$taskcard_path" || true)"
  if [[ "$header_begin_count" -ne 1 || "$header_end_count" -ne 1 ]]; then
    status="FAIL"
  fi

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
fi

echo "TASK_ID=$TASK_ID"
echo "HEADER_BEGIN_COUNT=$header_begin_count"
echo "HEADER_END_COUNT=$header_end_count"
echo "MODE_FOUND=$mode_found"
echo "MODE_COUNT=$mode_count"

if [[ "$status" == "PASS" ]]; then
  echo "$POLICY_ID=PASS"
  exit 0
fi

echo "$POLICY_ID=FAIL"
exit 1
