#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

LIB="scripts/release/_lib_release.sh"
if [[ ! -f "$LIB" ]]; then
  echo "FAIL: missing $LIB"
  exit 2
fi
# shellcheck disable=SC1090
source "$LIB"

require_on_main
require_clean_repo

FILE="docs/module_maps/module9_debug_reconciliation_v1.md"
if [[ ! -f "$FILE" ]]; then
  echo "FAIL: missing $FILE"
  exit 2
fi

TS="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

{
  echo
  echo "## Evidence Snapshot (Module 9) run ${TS}"
  echo
  echo "### Tags (Debug/Observability related)"
  echo '```text'
  git tag --list "NS-RAG-*" | sort || true
  git tag --list "NS-SE-*"  | sort || true
  git tag --list "NS-QA-DB-*" | sort || true
  git tag --list "NS-EVAL-*" | sort || true
  echo '```'
  echo
  echo "### Recent commits (debug keywords)"
  echo '```text'
  git --no-pager log --oneline --decorate -n 400 | rg -n "NS-RAG-|NS-SE-|NS-WF-|NS-QA-DB-|NS-EVAL-|Debug|Trace|Surface|Inspector|Diff|Glue|Orchestrator Trace|Ranking Surface" || true
  echo '```'
  echo
  echo "### Guard scripts present (ns_rag/ns_se/ns_wf/ns_eval/ns_qa_db)"
  echo '```text'
  find scripts/guards -maxdepth 1 -type f -name "ns_rag_*" 2>/dev/null | sort || true
  find scripts/guards -maxdepth 1 -type f -name "ns_se_*"  2>/dev/null | sort || true
  find scripts/guards -maxdepth 1 -type f -name "ns_wf_*"  2>/dev/null | sort || true
  find scripts/guards -maxdepth 1 -type f -name "ns_eval_*" 2>/dev/null | sort || true
  find scripts/guards -maxdepth 1 -type f -name "ns_qa_db_*" 2>/dev/null | sort || true
  echo '```'
} >> "$FILE"

echo "OK: appended snapshot to $FILE"
