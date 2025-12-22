#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

# Shared hard-checks
source "scripts/release/_lib_release.sh"
require_on_main
require_clean_repo

DOC="docs/module_maps/module10_dbqa_reconciliation_v1.md"
test -f "$DOC" || { echo "FAIL: missing doc: $DOC"; exit 2; }

TS="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

{
  echo
  echo "## Evidence Snapshot (Module 10) run ${TS}"
  echo
  echo "### Tags (DBQA related)"
  echo '```text'
  git tag --list "NS-QA-DB-*" | sort || true
  echo '```'
  echo
  echo "### Recent commits (DBQA keywords)"
  echo '```text'
  git --no-pager log --oneline --decorate -n 500 | rg -n "NS-QA-DB-|DBQA|dbqa|DB Config|Init QA|Admin Credential|Smoke Test|mysql-mocked|sqlite-only" || true
  echo '```'
  echo
  echo "### Guard scripts present (ns_qa_db)"
  echo '```text'
  find scripts/guards -maxdepth 1 -type f -name "ns_qa_db_*" 2>/dev/null | sort || true
  echo '```'
} >> "$DOC"

echo "OK: appended snapshot to ${DOC}"
exit 0
