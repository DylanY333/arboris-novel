#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

# Shared hard-checks
source scripts/release/_lib_release.sh
require_on_main
require_clean_repo

DOC="docs/module_maps/module8_worldbook_reconciliation_v1.md"
test -f "$DOC" || { echo "FAIL: missing doc: $DOC"; exit 1; }

TS="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

{
  echo
  echo "## Evidence Snapshot (Module 8) run ${TS}"
  echo
  echo "### Tags (Worldbook related)"
  echo '```text'
  git tag --list "NS-WB-*" | sort || true
  echo '```'
  echo
  echo "### Recent commits (Worldbook keywords)"
  echo '```text'
  git --no-pager log --oneline --decorate -n 400 | rg -n "NS-WB-|Worldbook|worldbook|Universe Pack|world_knowledge|normalization" || true
  echo '```'
  echo
  echo "### Guard scripts present (ns_wb)"
  echo '```text'
  find scripts/guards -maxdepth 1 -type f -name "ns_wb_*" 2>/dev/null | sort || true
  echo '```'
} >> "$DOC"

echo "OK: appended snapshot to $DOC"
exit 0
