#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

echo "=== NS-EVIDENCE-META-GUARD-v1 | RUN_ALL ==="
echo "root=$ROOT"

# Resolve rg deterministically for LaunchAgent runs.
if [[ -x "/opt/homebrew/bin/rg" ]]; then
  RG_BIN="/opt/homebrew/bin/rg"
elif command -v rg >/dev/null 2>&1; then
  RG_BIN="rg"
else
  echo "FAIL: rg not found"
  exit 1
fi

# Non-blocking by default; set EVIDENCE_GUARD_BLOCK=1 to enforce.
BLOCK_MODE="${EVIDENCE_GUARD_BLOCK:-0}"

missing=()

has_tag() {
  local pattern="$1"
  if git tag --list "$pattern" | "$RG_BIN" -q .; then
    return 0
  fi
  return 1
}

has_guard() {
  local pattern="$1"
  if find scripts/guards -maxdepth 1 -type f -name "$pattern" 2>/dev/null | "$RG_BIN" -q .; then
    return 0
  fi
  return 1
}

has_snapshot() {
  local file="$1"
  if [[ ! -f "$file" ]]; then
    return 1
  fi
  if "$RG_BIN" -q "Evidence Snapshot" "$file"; then
    return 0
  fi
  return 1
}

check_module() {
  local name="$1"
  local tag_pattern="$2"
  local guard_pattern="$3"
  local snapshot_file="$4"

  local tag_ok="yes"
  local guard_ok="yes"
  local snapshot_ok="yes"

  if ! has_tag "$tag_pattern"; then
    tag_ok="no"
  fi
  if ! has_guard "$guard_pattern"; then
    guard_ok="no"
  fi
  if ! has_snapshot "$snapshot_file"; then
    snapshot_ok="no"
  fi

  if [[ "$tag_ok" != "yes" || "$guard_ok" != "yes" || "$snapshot_ok" != "yes" ]]; then
    missing+=("$name | tag=$tag_ok | guard=$guard_ok | snapshot=$snapshot_ok")
  fi
}

check_module "Module1-Data" "NS-INGEST-*" "ns_ingest_*" "docs/module_maps/module1_data_reconciliation_v1.md"
check_module "Module2-Template" "NS-RAG-04*" "ns_rag_*" "docs/module_maps/module2_template_reconciliation_v1.md"
check_module "Module3-Orchestrator" "NS-RAG-01*" "ns_rag_*" "docs/module_maps/module3_orchestrator_reconciliation_v1.md"
check_module "Module4-StoryEngine" "NS-WF-*" "ns_wf_*" "docs/module_maps/module4_storyengine_reconciliation_v1.md"
check_module "Module5-Evaluator" "NS-EVAL-*" "ns_eval_*" "docs/module_maps/module5_evaluator_reconciliation_v1.md"
check_module "Module6-PromptEngine" "NS-PE-*" "ns_pe_*" "docs/module_maps/module6_promptengine_reconciliation_v1.md"
check_module "Module7-Character" "NS-CHAR-*" "ns_char_*" "docs/module_maps/module7_character_reconciliation_v1.md"
check_module "Module8-Worldbook" "NS-WB-*" "ns_wb_*" "docs/module_maps/module8_worldbook_reconciliation_v1.md"
check_module "Module9-Debug" "NS-RAG-012*" "ns_rag_*" "docs/module_maps/module9_debug_reconciliation_v1.md"
check_module "Module10-DBQA" "NS-QA-DB-*" "ns_qa_db_*" "docs/module_maps/module10_dbqa_reconciliation_v1.md"
check_module "Module11-Governance" "NS-GOV-*" "ns_gov_*" "docs/module_maps/module11_multichat_reconciliation_v1.md"
check_module "Module12-WritingDesk" "NS-UX-*" "ns_ux_*" "docs/module_maps/module12_writingdesk_reconciliation_v1.md"

if (( ${#missing[@]} > 0 )); then
  echo "--- evidence gaps ---"
  printf '%s\n' "${missing[@]}"
  if [[ "$BLOCK_MODE" == "1" ]]; then
    echo "FAIL: evidence meta-guard blocking enabled"
    exit 1
  fi
  echo "NON-BLOCKING: evidence gaps reported"
  exit 0
fi

echo "PASS"
exit 0
