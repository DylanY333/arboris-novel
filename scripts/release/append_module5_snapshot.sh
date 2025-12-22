#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

. "scripts/release/_lib_release.sh"

require_on_main
require_clean_repo

FILE="docs/module_maps/module5_evaluator_reconciliation_v1.md"
require_file_exists "$FILE"

TS="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

{
  echo
  echo "## Evidence Snapshot (Module 5) run ${TS}"
  echo
  echo "### Tags (Evaluator related)"
  echo '```text'
  git tag --list "NS-EVAL-*" | sort || true
  echo '```'
  echo
  echo "### Recent commits (Evaluator keywords)"
  echo '```text'
  git --no-pager log --oneline --decorate -n 400 | rg -n "NS-EVAL|EVAL-|evaluator|scene_quality_predictor|revision_advisor|rag_setting" || true
  echo '```'
  echo
  echo "### Guard scripts present (ns_eval_*)"
  echo '```text'
  find scripts/guards -maxdepth 1 -type f -name "ns_eval_*" 2>/dev/null | sort || true
  echo '```'
} >> "$FILE"

echo "OK: appended Module 5 snapshot to $FILE"
