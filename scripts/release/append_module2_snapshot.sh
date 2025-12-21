#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

# shellcheck source=scripts/release/_lib_release.sh
source "scripts/release/_lib_release.sh"

TARGET="docs/module_maps/module2_template_reconciliation_v1.md"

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
  git tag --list "NS-SYS-906*" | sort || true
  git tag --list "NS-EVAL-006*" | sort || true
  echo '```'

  echo
  echo "## 2B) Evidence Snapshot: recent commits (run ${TS})"
  echo '```text'
  git --no-pager log --oneline --decorate -n 400 | rg -n "NS-RAG-|NS-SYS-906|Template|template|Pattern|pattern|Beat|beat|Conflict|conflict|Ranking|ranking" || true
  echo '```'

  echo
  echo "## 2C) Evidence Snapshot: available guard scripts (run ${TS})"
  echo '```text'
  find scripts/guards -maxdepth 1 -type f -name "ns_rag_*" 2>/dev/null | sort || true
  find scripts/guards -maxdepth 1 -type f -name "ns_sys_*" 2>/dev/null | sort || true
  find scripts/guards -maxdepth 1 -type f -name "ns_eval_006*" 2>/dev/null | sort || true
  echo '```'
} >> "$TARGET"

echo "OK: appended evidence snapshot to $TARGET"
exit 0
