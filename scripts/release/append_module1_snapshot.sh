#!/usr/bin/env bash
set -euo pipefail

# Module 1 snapshot appender (HARD-CHECK v2)
# - ASCII-only output
# - Append-only (never edits prior snapshots)
# - Always emits complete fenced blocks

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

# Shared release helper (must exist)
# shellcheck source=/dev/null
source "scripts/release/_lib_release.sh"

require_on_main
require_clean_repo

TARGET="docs/module_maps/module1_data_reconciliation_v1.md"
if [[ ! -f "$TARGET" ]]; then
  echo "FAIL: missing target doc: $TARGET"
  exit 1
fi

TS="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

{
  echo
  echo "## Evidence Snapshot (Module 1) v2 run ${TS}"
  echo
  echo "### Tags (Data layer related)"
  echo '```text'
  git tag --list "NS-RAG-*" | sort || true
  git tag --list "NS-INGEST-*" | sort || true
  git tag --list "NS-WB-*" | sort || true
  git tag --list "NS-QA-DB-*" | sort || true
  echo '```'
  echo
  echo "### Recent commits (Data layer keywords)"
  echo '```text'
  git --no-pager log --oneline --decorate -n 300 | \
    rg -n "NS-RAG-|NS-INGEST-|NS-WB-|NS-QA-DB-|NS-CHAR-|EmbeddingService|VectorStore|RagEngine|IngestPipeline|Worldbook|DBQA|Ranking Surface|Trace Debug" || true
  echo '```'
  echo
  echo "### Guard scripts present (ns_rag/ns_ingest/ns_wb/ns_qa_db)"
  echo '```text'
  find scripts/guards -maxdepth 1 -type f -name "ns_rag_*" -print 2>/dev/null | sort || true
  find scripts/guards -maxdepth 1 -type f -name "ns_ingest_*" -print 2>/dev/null | sort || true
  find scripts/guards -maxdepth 1 -type f -name "ns_wb_*" -print 2>/dev/null | sort || true
  find scripts/guards -maxdepth 1 -type f -name "ns_qa_db_*" -print 2>/dev/null | sort || true
  echo '```'
} >> "$TARGET"

echo "OK: appended Module 1 snapshot v2 @ ${TS}"
exit 0
