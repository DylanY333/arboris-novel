#!/usr/bin/env bash
set -euo pipefail

echo "=== NS-PE-911-E2E-FullLoop-v1 | RUN_ALL ==="
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"
echo "root=$ROOT"

echo
echo "=== EVD-0 workspace status (porcelain) ==="
git status --porcelain

echo
echo "=== EVD-0 scope guard (tracked + untracked, file-level, ignore caches) ==="

# Exact allowed files (file-level lock)
allowed_file() {
  case "$1" in
    backend/app/services/prompt_engine/e2e_full_loop_v1.py) return 0 ;;
    backend/tests/prompt_engine/test_e2e_full_loop_v1.py) return 0 ;;
    scripts/guards/ns_pe_911_e2e_fullloop_v1_run_all.sh) return 0 ;;
    *) return 1 ;;
  esac
}

# Ignore cache artifacts deterministically
ignored_file() {
  case "$1" in
    */__pycache__/*) return 0 ;;
    *.pyc) return 0 ;;
    */.pytest_cache/*) return 0 ;;
    *) return 1 ;;
  esac
}

# Collect porcelain paths, expand dirs to files, drop ignored, de-dup.
changed="$(
  git status --porcelain | awk '{print $2}' | sed '/^$/d' | while IFS= read -r p; do
    if [ -d "$p" ]; then
      find "$p" -type f
    else
      echo "$p"
    fi
  done | while IFS= read -r f; do
    ignored_file "$f" && continue
    echo "$f"
  done | sort -u
)"

echo "changed:"
if [ -z "$changed" ]; then
  echo "  (none)"
else
  printf "%s\n" "$changed" | sed 's/^/  - /'
fi

bad=""
while IFS= read -r f; do
  [ -z "$f" ] && continue
  if ! allowed_file "$f"; then
    bad="${bad}${f}"$'\n'
  fi
done <<< "$changed"

if [ -n "$bad" ]; then
  echo "FAIL: workspace not clean: out-of-scope file(s) detected:"
  printf "%s" "$bad" | sed '/^$/d' | sed 's/^/  - /'
  exit 1
fi
echo "OK: scope clean"

echo
echo "=== EVD-1 dependency existence (MUST exist) ==="
DEP1="openspec/specs/prompt_engine/pe_e2e_dependencies_v1.md"
DEP2="docs/module_maps/module6_promptengine_canonical_paths_v1.md"
DEP3="backend/app/services/prompt_engine/e2e_render_snapshot_v1.py"
for d in "$DEP1" "$DEP2" "$DEP3"; do
  if [ -f "$d" ]; then
    echo "OK: exists: $d"
  else
    echo "FAIL: missing: $d"
    exit 1
  fi
done

echo
echo "=== EVD-2 py_compile ==="
python -m py_compile backend/app/services/prompt_engine/e2e_full_loop_v1.py
python -m py_compile backend/tests/prompt_engine/test_e2e_full_loop_v1.py
echo "OK: py_compile"

echo
echo "=== EVD-3 pytest (targeted, neutralize addopts) ==="
PYTHONPATH=backend pytest -q -o addopts= backend/tests/prompt_engine/test_e2e_full_loop_v1.py

echo
echo "PASS"
exit 0
