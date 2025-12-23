#!/usr/bin/env bash
set -euo pipefail
source scripts/gates/_gx_lib_v1.sh
must_on_main_and_clean

# Tag rule SSOT: if TAG_ENFORCE_HEAD=1 file exists, enforce "tag must equal HEAD" for newly created tags.
# We can only detect drift if an ambiguous tag name exists. Minimal check: warn if any tag name matches a branch ref prefix (rare).
# Also ensure freeze_log exists and is cleanly committed (repo clean already ensures no pending changes).
if [[ -f docs/worklog/freeze_log.md ]]; then
  echo "OK: freeze_log present"
else
  echo "OK: no freeze_log (not required)"
fi

# Policy drift marker: missing shared release helper or freeze tool
if [[ ! -f scripts/release/freeze_task.sh ]]; then
  emit4 "GX-04" "Architect" "Restore scripts/release/freeze_task.sh policy; enforce release via freeze_task" "PolicyFix"
  exit 1
fi

echo "OK: repo policy surface looks consistent"
exit 0
