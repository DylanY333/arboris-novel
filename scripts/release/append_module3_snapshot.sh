#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

# shellcheck source=/dev/null
source scripts/release/_lib_release.sh
require_on_main
require_clean_repo

FILE="docs/module_maps/module3_orchestrator_reconciliation_v1.md"
if [[ ! -f "$FILE" ]]; then
  echo "FAIL: missing doc: $FILE"
  exit 1
fi

TS="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

{
  echo
  echo "## Evidence Snapshot (Module 3) run ${TS}"
  echo
  echo "### Tags (Orchestrator/RAG/Workflow related)"
  echo '```text'
  git tag --list "NS-RAG-*" | sort || true
  git tag --list "NS-WF-*"  | sort || true
  echo '```'
  echo
  echo "### Recent commits (Orchestrator keywords)"
  echo '```text'
  git --no-pager log --oneline --decorate -n 400 | rg -n "NS-RAG-|NS-WF-|NS-SE-|orchestrator|Orchestrator|AuthorSceneRequest|Query Planner|Material Grouping|Trace|Explain" || true
  echo '```'
  echo
  echo "### Guard scripts present (ns_rag/ns_wf/ns_se)"
  echo '```text'
  find scripts/guards -maxdepth 1 -type f \( -name "ns_rag_*" -o -name "ns_wf_*" -o -name "ns_se_*" \) 2>/dev/null | sort || true
  echo '```'
} >> "$FILE"

echo "OK: appended snapshot to $FILE"
exit 0
