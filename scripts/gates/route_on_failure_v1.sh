#!/usr/bin/env bash
set -euo pipefail

# usage:
#   bash scripts/gates/route_on_failure_v1.sh --from-stdin
#   bash scripts/gates/route_on_failure_v1.sh --file path
#
# It classifies gate using scripts/gates/gate_tree_classify_v1.sh
# then maps gate -> owner/action/task_type using SSOT.

usage() {
  cat <<'USAGE'
usage:
  bash scripts/gates/route_on_failure_v1.sh --from-stdin
  bash scripts/gates/route_on_failure_v1.sh --file <path>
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
  [[ -f "$FILE" ]] || { echo "FAIL: file not found: $FILE"; exit 2; }
  TEXT="$(cat "$FILE")"
elif [[ "$MODE" == "stdin" ]]; then
  TEXT="$(cat)"
else
  echo "FAIL: must provide --from-stdin or --file"
  usage
  exit 2
fi

# Gate classify
OUT="$(printf "%s" "$TEXT" | bash scripts/gates/gate_tree_classify_v1.sh --from-stdin)"
GATE="$(echo "$OUT" | rg -n '^gate=' | sed -E 's/^gate=//' | head -n1)"

emit() {
  local gate="$1" owner="$2" next="$3" ttype="$4"
  echo "gate=$gate"
  echo "owner=$owner"
  echo "next=$next"
  echo "task_type=$ttype"
  exit 0
}

case "$GATE" in
  G0) emit "$GATE" "Human+Builder" "Clean workspace; isolate branch; rerun same guard" "EnvFix" ;;
  G1) emit "$GATE" "Architect or Builder" "If scope not file-locked -> Architect TaskCard fix; else guard fix" "ToolingFix" ;;
  G2) emit "$GATE" "Architect" "Create Spec Delta / freeze deps; rerun" "SpecDelta" ;;
  G3) emit "$GATE" "Builder" "Resubmit script-only stdout + exit=0 + evidence_reply_pack" "ToolingFix" ;;
  G4) emit "$GATE" "Architect+Builder" "Stabilize canonical validation; ensure bounded non-interactive" "SpecDelta" ;;
  G5) emit "$GATE" "Codex" "Fix code/tests within allowed files; rerun same guard" "ImplFix" ;;
  GX-01) emit "$GATE" "Human(Environment)" "Fix .git permissions/locks; rerun" "EnvFix" ;;
  GX-02) emit "$GATE" "Builder+Human(Environment)" "Make guard bash-portable; enforce bash; rerun" "ToolingFix" ;;
  GX-03) emit "$GATE" "Human(Environment)" "Install tools / fix PATH; rerun" "EnvFix" ;;
  GX-04) emit "$GATE" "PM+Builder" "Apply policy SSOT (tag=head, worklog); commit worklog; rerun" "PMDecision" ;;
  GX-05) emit "$GATE" "Architect+Builder" "Define test strategy SSOT; update guard accordingly" "SpecDelta" ;;
  UNCLASSIFIED) emit "$GATE" "Human+Architect" "Add classifier rule or map to GX; do not guess" "TBD" ;;
  *) emit "$GATE" "Human+Architect" "Unknown gate; treat as UNCLASSIFIED" "TBD" ;;
esac
