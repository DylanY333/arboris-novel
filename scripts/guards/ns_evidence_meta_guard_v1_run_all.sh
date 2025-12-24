#!/usr/bin/env bash
set -euo pipefail

echo "=== NS-EVIDENCE-META-GUARD-v1 | RUN_ALL ==="
ROOT="$(git rev-parse --show-toplevel)"
echo "root=$ROOT"
cd "$ROOT"

# Non-blocking by default; set EVIDENCE_GUARD_BLOCK=1 to fail on gaps.
BLOCK="${EVIDENCE_GUARD_BLOCK:-0}"

SSOT="docs/contract/evidence_tag_policy_v1.md"
test -f "$SSOT" || { echo "FAIL: missing SSOT: $SSOT"; exit 2; }

head_sha="$(git rev-parse --short HEAD)"

# Read SSOT lines: ModuleKey: glob,glob...
# Return 0 if ANY matching tag resolves to HEAD (tag=HEAD SSOT), else 1.
tag_ok_for_module() {
  local module_key="$1"
  local line globs g tag tag_commit

  line="$(rg -n "^${module_key}:" "$SSOT" 2>/dev/null | head -n 1 | sed -E 's/^[0-9]+://')"
  [[ -n "$line" ]] || return 1

  globs="$(echo "$line" | sed -E 's/^[^:]+:\s*//')"
  [[ -n "$globs" ]] || return 1

  IFS=',' read -r -a arr <<< "$globs"
  for g in "${arr[@]}"; do
    g="$(echo "$g" | sed 's/^[[:space:]]*//; s/[[:space:]]*$//')"
    [[ -n "$g" ]] || continue
    # For each tag matching this glob, ensure it points to HEAD.
    while IFS= read -r tag; do
      [[ -n "$tag" ]] || continue
      tag_commit="$(git rev-parse --short "refs/tags/${tag}^{}" 2>/dev/null || true)"
      if [[ "$tag_commit" == "$head_sha" ]]; then
        return 0
      fi
    done < <(git tag --list "$g" | sort)
  done
  return 1
}

# Guard existence: we treat "guard=yes" if any ns_* guard exists for that module family.
guard_exists() {
  local pattern="$1"
  find scripts/guards -maxdepth 1 -type f -name "$pattern" >/dev/null 2>&1
}

# Snapshot existence: reconciliation docs exist (module maps), plus optional append script.
snapshot_exists() {
  local doc="$1"
  test -f "$doc"
}

echo "--- evidence gaps ---"

# Module key SSOT names (must match SSOT left column exactly)
# For snapshots, we use reconciliation docs where present.
declare -a rows=(
  "Module1-Data|docs/module_maps/module1_data_reconciliation_v1.md|ns_rag_*"
  "Module2-Template|docs/module_maps/module2_template_reconciliation_v1.md|ns_rag_*"
  "Module3-Orchestrator|docs/module_maps/module3_orchestrator_reconciliation_v1.md|ns_rag_*"
  "Module4-StoryEngine|docs/module_maps/module4_storyengine_reconciliation_v1.md|ns_se_*"
  "Module5-Evaluator|docs/module_maps/module5_evaluator_reconciliation_v1.md|ns_eval_*"
  "Module6-PromptEngine|docs/module_maps/module6_promptengine_reconciliation_v1.md|ns_pe_*"
  "Module7-Character|docs/module_maps/module7_character_reconciliation_v1.md|ns_char_*"
  "Module8-Worldbook|docs/module_maps/module8_worldbook_reconciliation_v1.md|ns_wb_*"
  "Module9-Debug|docs/module_maps/module9_debug_reconciliation_v1.md|ns_rag_*"
  "Module10-DBQA|docs/module_maps/module10_dbqa_reconciliation_v1.md|ns_qa_db_*"
  "Module11-MultiChat|docs/module_maps/module11_multichat_reconciliation_v1.md|ns_sys_*"
  "Module12-WritingDesk|docs/module_maps/module12_writingdesk_reconciliation_v1.md|ns_ux_*"
)

fail_count=0

for r in "${rows[@]}"; do
  IFS='|' read -r mod doc gpat <<< "$r"

  tag="no"
  guard="no"
  snap="no"

  if tag_ok_for_module "$mod"; then tag="yes"; fi
  if guard_exists "$gpat"; then guard="yes"; fi
  if snapshot_exists "$doc"; then snap="yes"; fi

  # report only if any gap remains
  if [[ "$tag" != "yes" || "$guard" != "yes" || "$snap" != "yes" ]]; then
    echo "${mod} | tag=${tag} | guard=${guard} | snapshot=${snap}"
    ((fail_count+=1)) || true
  fi
done

if [[ "$fail_count" -eq 0 ]]; then
  echo "OK: no evidence gaps"
fi

if [[ "$BLOCK" == "1" && "$fail_count" -ne 0 ]]; then
  echo "FAIL: evidence gaps found (blocking)"
  exit 1
fi

echo "NON-BLOCKING: evidence gaps reported"
exit 0
