#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

# Shared hard checks (main + clean) via helper lib
# shellcheck disable=SC1091
source "scripts/release/_lib_release.sh"
require_on_main
require_clean_repo

DOC="docs/module_maps/module1_data_reconciliation_v1.md"
test -f "$DOC" || { echo "FAIL: missing $DOC"; exit 1; }

TS="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

{
  echo
  echo "## Evidence Snapshot (Module 1) run ${TS}"
  echo
  echo "### Tags (Data layer related)"
  echo '```text'
  git tag --list "NS-RAG-*"   | sort || true
  git tag --list "NS-INGEST-*"| sort || true
  git tag --list "NS-WB-*"    | sort || true
  git tag --list "NS-QA-DB-*" | sort || true
  git tag --list "NS-CHAR-*"  | sort || true
  echo '```'

  echo
  echo "### Recent commits (Data layer keywords)"
  echo '```text'
  git --no-pager log --oneline --decorate -n 400 | \
    rg -n "NS-RAG-|NS-INGEST-|NS-WB-|NS-QA-DB-|NS-CHAR-|EmbeddingService|VectorStore|RagEngine|IngestPipeline|Worldbook|DBQA|Ranking Surface|Trace Debug" || true
  echo '```'

  echo
  echo "### Guard scripts present (ns_rag/ns_ingest/ns_wb/ns_qa_db)"
  echo '```text'
  find scripts/guards -maxdepth 1 -type f -name "ns_rag_*"    2>/dev/null | sort || true
  find scripts/guards -maxdepth 1 -type f -name "ns_ingest_*" 2>/dev/null | sort || true
  find scripts/guards -maxdepth 1 -type f -name "ns_wb_*"     2>/dev/null | sort || true
  find scripts/guards -maxdepth 1 -type f -name "ns_qa_db_*"  2>/dev/null | sort || true
  echo '```'
} >> "$DOC"

echo "OK: appended snapshot to $DOC"
exit 0
