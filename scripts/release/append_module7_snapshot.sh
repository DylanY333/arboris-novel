#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

# shared hard checks
# shellcheck disable=SC1091
source scripts/release/_lib_release.sh
require_on_main
require_clean_repo

FILE="docs/module_maps/module7_character_reconciliation_v1.md"
require_file_exists "$FILE"

TS="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

{
  echo
  echo "## Evidence Snapshot (Module 7) run ${TS}"
  echo
  echo "### Tags (Character related)"
  echo '```text'
  git tag --list "NS-CHAR-*" | sort || true
  echo '```'
  echo
  echo "### Recent commits (Character keywords)"
  echo '```text'
  git --no-pager log --oneline --decorate -n 400 | rg -n "NS-CHAR-|Character|CITAF|Squad" || true
  echo '```'
  echo
  echo "### Guard scripts present (ns_char)"
  echo '```text'
  find scripts/guards -maxdepth 1 -type f -name "ns_char_*" 2>/dev/null | sort || true
  echo '```'
} >> "$FILE"

echo "OK: appended snapshot to ${FILE}"
exit 0
