#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

source scripts/gates/_lib_gate_v1.sh

usage() {
  cat <<'USAGE'
usage:
  bash scripts/gates/codex_preflight_marshal_v1.sh \
    --taskid <TASK_ID> \
    --type <spec|impl|governance|release> \
    --allowed <file1,file2,...> \
    [--deps <path1,path2,...>] \
    [--need-rg <pattern@path,pattern@path,...>] \
    [--forbid-py <pcre_regex>] \
    [--pytest <pytest_cmd>]

notes:
- This script is ASCII-only and repo-local.
- It is designed to be run BEFORE Codex writes any file.
- It exits 0 only when the task is "one-pass safe" under your governance rules.
USAGE
}

TASK_ID=""
TYPE=""
ALLOWED_CSV=""
DEPS_CSV=""
NEED_RG_CSV=""
FORBID_PY=""
PYTEST_CMD=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --taskid) TASK_ID="$2"; shift 2 ;;
    --type) TYPE="$2"; shift 2 ;;
    --allowed) ALLOWED_CSV="$2"; shift 2 ;;
    --deps) DEPS_CSV="$2"; shift 2 ;;
    --need-rg) NEED_RG_CSV="$2"; shift 2 ;;
    --forbid-py) FORBID_PY="$2"; shift 2 ;;
    --pytest) PYTEST_CMD="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "FAIL: unknown arg: $1"; usage; exit 2 ;;
  esac
done

[[ -n "$TASK_ID" ]] || { echo "FAIL: missing --taskid"; exit 2; }
[[ -n "$TYPE" ]] || { echo "FAIL: missing --type"; exit 2; }
[[ -n "$ALLOWED_CSV" ]] || { echo "FAIL: missing --allowed"; exit 2; }

IFS=',' read -r -a ALLOWED <<< "$ALLOWED_CSV"
IFS=',' read -r -a DEPS <<< "${DEPS_CSV:-}"
IFS=',' read -r -a NEED_RG <<< "${NEED_RG_CSV:-}"

echo "=== CODEX PREFLIGHT MARSHAL v1 ==="
echo "root=$ROOT"
echo "task=$TASK_ID"
echo "type=$TYPE"
echo

echo "=== P0: tool sanity ==="
python -V >/dev/null 2>&1 || die "python not available"
rg --version >/dev/null 2>&1 || die "rg not available"
echo "OK: python+rg present"
echo

echo "=== P1: workspace must be clean (tracked+untracked, ignoring caches) ==="
# Clean means: after filtering ignore patterns, there are no changed paths at all.
changed="$(list_changed_paths | filter_ignored_paths || true)"
if [[ -n "$changed" ]]; then
  echo "FAIL: repo not clean (non-ignored changes exist):"
  echo "$changed" | sed 's/^/  - /'
  echo 'BUILDER STOP - Workspace not clean - isolate this TaskID on a clean branch.'
  exit 1
fi
echo "OK: clean"
echo

echo "=== P2: scope must be file-locked (no directories) ==="
for a in "${ALLOWED[@]}"; do
  [[ -z "$a" ]] && continue
  [[ "$a" != */ ]] || die "scope contains directory (must be file path): $a"
done
echo "OK: file-level scope"
echo

echo "=== P3: dependency files (MUST exist if declared) ==="
if [[ ${#DEPS[@]} -gt 0 && -n "${DEPS[0]}" ]]; then
  require_files_exist "${DEPS[@]}"
else
  echo "OK: no deps declared"
fi
echo

echo "=== P4: SSOT rg-hittable checks (MUST hit) ==="
if [[ ${#NEED_RG[@]} -gt 0 && -n "${NEED_RG[0]}" ]]; then
  for item in "${NEED_RG[@]}"; do
    [[ -z "$item" ]] && continue
    # format: pattern@path
    pat="${item%@*}"
    path="${item#*@}"
    [[ -n "$pat" && -n "$path" ]] || die "bad need-rg item (pattern@path): $item"
    [[ -f "$path" ]] || die "need-rg path missing: $path"
    echo "--- rg must hit: $pat @ $path"
    rg_must_hit "$pat" "$path" >/dev/null || exit 1
  done
  echo "OK: all rg hits non-empty"
else
  echo "OK: no rg-hit requirements"
fi
echo

echo "=== P5: forbid tokens in non-comment python code (optional) ==="
if [[ -n "$FORBID_PY" ]]; then
  # check only python files in ALLOWED list that exist (or will exist)
  for a in "${ALLOWED[@]}"; do
    [[ "$a" == *.py ]] || continue
    [[ -f "$a" ]] || continue
    py_forbidden_noncomment "$a" "$FORBID_PY"
  done
else
  echo "OK: no forbidden python regex"
fi
echo

echo "=== P6: pytest command (optional, SHOULD be provided for impl tasks) ==="
if [[ -n "$PYTEST_CMD" ]]; then
  echo "pytest_cmd=$PYTEST_CMD"
  echo "NOTE: This script does NOT run pytest; it only records the declared command."
  echo "OK: pytest command declared"
else
  if [[ "$TYPE" == "impl" ]]; then
    echo "FAIL: impl task requires --pytest to be declared (one-pass rule)"
    echo 'BUILDER STOP - Evidence not script-only - Architect tooling required'
    exit 1
  fi
  echo "OK: no pytest required (non-impl)"
fi
echo

echo "PASS"
exit 0
