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

if [[ -z "$diff_path" || ! -f "$diff_path" ]]; then
  status="FAIL"
else
  paths="$(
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
    if is_forbidden "$path"; then
      echo "FORBIDDEN_PATH=$path"
      forbidden_count=$((forbidden_count + 1))
    fi
  done <<EOF
$paths
EOF
fi

echo "TASK_ID=$TASK_ID"
echo "FORBIDDEN_COUNT=$forbidden_count"

if [[ "$status" == "PASS" && "$forbidden_count" -eq 0 ]]; then
  echo "$POLICY_ID=PASS"
  exit 0
fi

echo "$POLICY_ID=FAIL"
exit 1
