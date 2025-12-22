#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

source "scripts/release/_lib_release.sh"
require_on_main
require_clean_repo

DOC="docs/module_maps/module12_writingdesk_reconciliation_v1.md"
test -f "$DOC" || { echo "FAIL: missing doc: $DOC"; exit 2; }

TS="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

{
  echo
  echo "## Evidence Snapshot (Module 12) run ${TS}"

  echo
  echo "### Tags (NS-UX/NS-WF/NS-SE related)"
  echo '```text'
  git tag --list "NS-UX-*" | sort || true
  git tag --list "NS-WF-*" | sort || true
  git tag --list "NS-SE-*" | sort || true
  echo '```'

  echo
  echo "### Recent commits (WritingDesk/Workflow/StoryEngine keywords)"
  echo '```text'
  git --no-pager log --oneline --decorate -n 800 | rg -n "NS-UX-|NS-WF-|NS-SE-|WritingDesk|writingdesk|Evaluator Preview|Assist Panel|Scene Workspace|StoryEngine Debug|Payload Diff|Context Inspector|Scenario Flow" || true
  echo '```'

  echo
  echo "### Guard scripts present (ns_ux/ns_wf/ns_se)"
  echo '```text'
  find scripts/guards -maxdepth 1 -type f -name "ns_ux_*" 2>/dev/null | sort || true
  find scripts/guards -maxdepth 1 -type f -name "ns_wf_*" 2>/dev/null | sort || true
  find scripts/guards -maxdepth 1 -type f -name "ns_se_*" 2>/dev/null | sort || true
  echo '```'
} >> "$DOC"

echo "OK: appended snapshot to ${DOC}"
exit 0
