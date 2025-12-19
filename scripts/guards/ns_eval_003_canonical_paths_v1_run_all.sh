#!/usr/bin/env bash
set -euo pipefail

echo "=== NS-EVAL-003-Delta-CanonicalPaths-v1 | RUN_ALL ==="

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

paths=(
  "backend/app/services/evaluator/rag_setting_evaluator_v1.py"
  "backend/tests/evaluator/test_rag_setting_evaluator_v1.py"
  "openspec/specs/eval/rag_setting_evaluator_constants_v1.md"
)

missing=0

for p in "${paths[@]}"; do
  if [[ -f "$p" ]]; then
    echo "OK: exists: $p"
  else
    echo "FAIL: missing: $p"
    missing=1
  fi
done

if [[ $missing -ne 0 ]]; then
  echo "STOP: canonical path missing"
  exit 1
fi

echo "PASS: all canonical paths exist"
exit 0
