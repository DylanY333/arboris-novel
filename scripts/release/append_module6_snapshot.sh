#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

# shellcheck source=/dev/null
source scripts/release/_lib_release.sh
require_on_main
require_clean_repo

FILE="docs/module_maps/module6_promptengine_reconciliation_v1.md"
if [[ ! -f "$FILE" ]]; then
  echo "FAIL: missing doc: $FILE"
  exit 1
fi

TS="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

{
  echo
  echo "## Evidence Snapshot (Module 6) run ${TS}"
  echo
  echo "### Tags (PromptEngine related)"
  echo '```text'
  git tag --list "NS-PE-*" | sort || true
  echo '```'
  echo
  echo "### Recent commits (PromptEngine keywords)"
  echo '```text'
  git --no-pager log --oneline --decorate -n 400 | rg -n "NS-PE-|PromptEngine|prompt_engine|prompt_orchestrator|FullLoop|SnapshotRenderer|Golden" || true
  echo '```'
  echo
  echo "### Guard scripts present (ns_pe_*)"
  echo '```text'
  find scripts/guards -maxdepth 1 -type f -name "ns_pe_*" 2>/dev/null | sort || true
  echo '```'
} >> "$FILE"

echo "OK: appended snapshot to $FILE"
exit 0
