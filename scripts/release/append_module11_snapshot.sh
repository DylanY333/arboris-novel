#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

source "scripts/release/_lib_release.sh"
require_on_main
require_clean_repo

DOC="docs/module_maps/module11_multichat_reconciliation_v1.md"
test -f "$DOC" || { echo "FAIL: missing doc: $DOC"; exit 2; }

TS="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

{
  echo
  echo "## Evidence Snapshot (Module 11) run ${TS}"

  echo
  echo "### Tags (NS-SYS related)"
  echo '```text'
  git tag --list "NS-SYS-*" | sort || true
  echo '```'

  echo
  echo "### Recent commits (Multi-Chat / governance keywords)"
  echo '```text'
  git --no-pager log --oneline --decorate -n 800 | rg -n "NS-SYS-|Multi-Chat|three_roles_contract|contract|reviewer_reply_template|freeze_task|openspec_validate|module_maps" || true
  echo '```'

  echo
  echo "### Guard scripts present (ns_sys)"
  echo '```text'
  find scripts/guards -maxdepth 1 -type f -name "ns_sys_*" 2>/dev/null | sort || true
  echo '```'

  echo
  echo "### Contract docs present (docs/contract)"
  echo '```text'
  ls -la docs/contract 2>/dev/null || true
  echo '```'
} >> "$DOC"


echo "OK: appended snapshot to ${DOC}"
exit 0
