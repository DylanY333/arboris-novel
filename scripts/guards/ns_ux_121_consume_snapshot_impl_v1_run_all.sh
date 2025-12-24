#!/usr/bin/env bash
set -euo pipefail

echo "=== NS-UX-121-WritingDesk-Minimal-Consume-Impl-v1 | RUN_ALL ==="
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"
echo "root=$ROOT"

echo

echo "=== EVD-0 workspace status (porcelain) ==="
git status --porcelain=v1 -uall

echo

echo "=== EVD-0 scope guard (ONLY 3 files) ==="
ALLOWED=(
"backend/app/services/writingdesk/consume_snapshot_v1.py"
"backend/tests/writingdesk/test_consume_snapshot_v1.py"
"scripts/guards/ns_ux_121_consume_snapshot_impl_v1_run_all.sh"
)
changed="$(git status --porcelain=v1 -uall | awk '{print $2}' | sort -u)"
bad=()
while IFS= read -r f; do
  [[ -z "$f" ]] && continue
  ok=0
  for a in "${ALLOWED[@]}"; do [[ "$f" == "$a" ]] && ok=1 && break; done
  [[ $ok -eq 0 ]] && bad+=("$f")
done <<< "$changed"
if [[ ${#bad[@]} -ne 0 ]]; then
  echo "FAIL: out-of-scope:"
  printf " - %s\n" "${bad[@]}"
  exit 1
fi

echo "OK: scope clean"

echo

echo "=== EVD-1 SSOT deps existence (MUST exist) ==="
test -f "docs/module_maps/module12_writingdesk_consume_snapshot_v1.md" || { echo "FAIL: missing SSOT consume contract"; exit 1; }
test -f "openspec/specs/prompt_engine/pe_e2e_dependencies_v1.md" || { echo "FAIL: missing E2E deps SSOT"; exit 1; }
test -f "docs/module_maps/module12_writingdesk_consume_snapshot_paths_v1.md" || { echo "FAIL: missing canonical paths SSOT"; exit 1; }
echo "OK: SSOT deps exist"

echo

echo "=== EVD-2 py_compile ==="
PYTHONPATH=backend python -m py_compile backend/app/services/writingdesk/consume_snapshot_v1.py
echo "OK: py_compile"

echo

echo "=== EVD-3 pytest (targeted, neutralize addopts) ==="
PYTHONPATH=backend pytest -q -o addopts= backend/tests/writingdesk/test_consume_snapshot_v1.py

echo
echo "PASS"
exit 0
