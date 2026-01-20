#!/usr/bin/env bash
set -euo pipefail

echo "=== MSWEA-GITIGNORE-DRIFT-GUARD-V1 | RUN_ALL ==="

echo "EVD-0=gitignore-diff"
diff_output="$(git diff -- .gitignore)"
if [ -z "${diff_output}" ]; then
  echo "GITIGNORE_DIFF_EMPTY=1"
else
  printf "%s\n" "${diff_output}" | sed -n '1,20p'
fi

echo "EVD-1=taskmap-evidence-tracked"
set +e
git ls-files --error-unmatch "docs/mswea/evidence/taskmap_reconciliation_v1.json" >/dev/null 2>&1
tracked_exit=$?
set -e
if [ "${tracked_exit}" -eq 0 ]; then
  echo "TASKMAP_EVIDENCE_TRACKED=1"
else
  echo "TASKMAP_EVIDENCE_TRACKED=0"
  echo "TASKMAP_EVIDENCE_PATH=docs/mswea/evidence/taskmap_reconciliation_v1.json"
  echo "TASKMAP_EVIDENCE_TRACKED_EXIT=${tracked_exit}"
  echo "exit=1"
  exit 1
fi

echo "exit=0"
