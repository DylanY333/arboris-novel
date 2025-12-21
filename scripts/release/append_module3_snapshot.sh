#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

# shellcheck source=scripts/release/_lib_release.sh
source "scripts/release/_lib_release.sh"

TARGET="docs/module_maps/module3_orchestrator_reconciliation_v1.md"

parse_guard_tag_args "$@"

require_on_main
require_clean_repo
require_file_exists "$TARGET"
require_tag_exists "$TAG"
require_guard_pass "$GUARD"

TS="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

{
  echo
  echo "## 2A) Evidence Snapshot: tags (run ${TS})"
  echo '```text'
  git tag --list "NS-RAG-*" | sort || true
  git tag --list "NS-WF-*"  | sort || true
  git tag --list "NS-SE-*"  | sort || true
  echo '```'

  echo
  echo "## 2B) Evidence Snapshot: recent commits (run ${TS})"
  echo '```text'
  # NOTE: Avoid matching macOS /bin/ASR by not using bare "ASR" token.
  git --no-pager log --oneline --decorate -n 400 | rg -n "NS-RAG-|NS-WF-|NS-SE-|Orchestrator|orchestrator|AuthorSceneRequest|Query Planner|Material Grouping|Trace|Explain" || true
  echo '```'

  echo
  echo "## 2C) Evidence Snapshot: available guard scripts (run ${TS})"
  echo '```text'
  find scripts/guards -maxdepth 1 -type f -name "ns_rag_*" 2>/dev/null | sort || true
  find scripts/guards -maxdepth 1 -type f -name "ns_wf_*"  2>/dev/null | sort || true
  find scripts/guards -maxdepth 1 -type f -name "ns_se_*"  2>/dev/null | sort || true
  echo '```'
} >> "$TARGET"

echo "OK: appended evidence snapshot to $TARGET"
exit 0
