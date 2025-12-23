#!/usr/bin/env bash
set -euo pipefail

# Gate Tree classifier v1
# Usage:
#   bash scripts/gates/gate_tree_classify_v1.sh --from-stdin
#   bash scripts/gates/gate_tree_classify_v1.sh --file path/to/stdout.txt
#
# Output:
#   gate=<GateID>
#   owner=<Owner>
#   action=<Action/STOP>

usage() {
  cat <<'USAGE'
usage:
  bash scripts/gates/gate_tree_classify_v1.sh --from-stdin
  bash scripts/gates/gate_tree_classify_v1.sh --file <path>

notes:
- This is a classifier only (no fixes).
- Matching is keyword-based and deterministic.
USAGE
}

MODE=""
FILE=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --from-stdin) MODE="stdin"; shift ;;
    --file) MODE="file"; FILE="${2:-}"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "FAIL: unknown arg: $1"; usage; exit 2 ;;
  esac
done

if [[ "$MODE" == "file" ]]; then
  [[ -n "$FILE" ]] || { echo "FAIL: --file requires path"; exit 2; }
  [[ -f "$FILE" ]] || { echo "FAIL: file not found: $FILE"; exit 2; }
  TEXT="$(cat "$FILE")"
elif [[ "$MODE" == "stdin" ]]; then
  TEXT="$(cat)"
else
  echo "FAIL: must provide --from-stdin or --file"
  usage
  exit 2
fi

emit() {
  local gate="$1" owner="$2" action="$3"
  echo "gate=${gate}"
  echo "owner=${owner}"
  echo "action=${action}"
  exit 0
}

# GX-01 Git/FS permissions
echo "$TEXT" | rg -n "Operation not permitted|index\.lock|cannot create .*\.git/.*\.lock" >/dev/null 2>&1 \
  && emit "GX-01" "Human(Environment)" "Fix .git permissions/ownership; rerun"

# GX-02 shell mismatch
echo "$TEXT" | rg -n "mapfile: command not found|no such file or directory: /usr/bin/zsh|zsh: command not found: mapfile" >/dev/null 2>&1 \
  && emit "GX-02" "Builder+Human(Environment)" "Make guard bash-portable or run via bash; rerun"

# GX-03 toolchain missing
echo "$TEXT" | rg -n "rg: command not found|pytest: command not found|openspec: command not found" >/dev/null 2>&1 \
  && emit "GX-03" "Human(Environment)" "Install tools / fix PATH; rerun"

# GX-05 global addopts/coverage pollution
echo "$TEXT" | rg -n "Required test coverage of .* not reached|fail-under=|PYTEST_ADDOPTS|addopts" >/dev/null 2>&1 \
  && emit "GX-05" "Architect+Builder" "Define canonical pytest strategy (targeted vs full) in SSOT/TaskCard; rerun"

# G0 workspace not clean / scope dirty
echo "$TEXT" | rg -n "Workspace not clean|repo not clean|out-of-scope change detected|BAD: files outside scope" >/dev/null 2>&1 \
  && emit "G0" "Builder+Human(Environment)" "Clean workspace / isolate branch; rerun"

# G1 scope not file-locked
echo "$TEXT" | rg -n "Scope not file-locked|scope contains directory|directory-level untracked" >/dev/null 2>&1 \
  && emit "G1" "Architect" "Fix TaskCard scope to exact files; rerun"

# G2 SSOT/spec silence
echo "$TEXT" | rg -n "Spec Silence|SSOT missing|required token missing|missing required file:|ssot_count:\s*0" >/dev/null 2>&1 \
  && emit "G2" "Architect" "Issue Spec Delta / freeze dependencies; rerun"

# G3 evidence missing
echo "$TEXT" | rg -n "Evidence Missing|Script Required|stdout not provided|missing exit=" >/dev/null 2>&1 \
  && emit "G3" "Builder" "Resubmit using repo-local script stdout + exit=0; rerun"

# G4 validation termination
echo "$TEXT" | rg -n "spinner|Validating\.\.\.|interactive menu|What would you like to validate\?" >/dev/null 2>&1 \
  && emit "G4" "Architect+Builder" "Make validation bounded+non-interactive canonical; rerun"

# G5 runtime/test fail
echo "$TEXT" | rg -n "py_compile|SyntaxError|ImportError|ModuleNotFoundError|FAILED|[0-9]+ failed|exit=2" >/dev/null 2>&1 \
  && emit "G5" "Codex" "Fix within scope; rerun guard"

emit "UNCLASSIFIED" "Human+Architect" "Add new classifier rule or mark as GX; do not guess"
