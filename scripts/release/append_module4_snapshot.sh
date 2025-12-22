#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

# shared hard checks
# shellcheck source=/dev/null
source scripts/release/_lib_release.sh
require_on_main
require_clean_repo

FILE="docs/module_maps/module4_storyengine_reconciliation_v1.md"
if [[ ! -f "$FILE" ]]; then
  echo "FAIL: missing doc: $FILE"
  exit 1
fi

TS="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

{
  echo
  echo "## Evidence Snapshot (Module 4) run ${TS}"
  echo
  echo "### Tags (StoryEngine/Workflow related)"
  echo '```text'
  git tag --list "NS-SE-*" | sort || true
  git tag --list "NS-WF-*" | sort || true
  echo '```'
  echo
  echo "### Recent commits (StoryEngine/Workflow/PromptEngine keywords)"
  echo '```text'
  git --no-pager log --oneline --decorate -n 400 | rg -n "NS-SE-|NS-WF-|NS-PE-|StoryEngine|Payload v3|Auto-RAG|Scenario|Evaluator Preview|prompt_orchestrator|story_auto_rag|prompt_engine" || true
  echo '```'
  echo
  echo "### Guard scripts present (ns_se/ns_wf/ns_pe)"
  echo '```text'
  find scripts/guards -maxdepth 1 -type f \( -name "ns_se_*" -o -name "ns_wf_*" -o -name "ns_pe_*" \) 2>/dev/null | sort || true
  echo '```'
} >> "$FILE"

echo "OK: appended snapshot to $FILE"
exit 0
