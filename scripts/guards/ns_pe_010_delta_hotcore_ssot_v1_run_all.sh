#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

TASK_ID="NS-PE-010-Delta-HotCore-SSOT-v1"
DOC="docs/contract/hot_core_policy_v1.md"
INDEX="knowledge_hot_core/knowledge_index.json"

echo "=== ${TASK_ID} | RUN_ALL ==="
echo "root=$ROOT"

echo
echo "=== EVD-0 workspace status (porcelain) ==="
git status --porcelain || true

echo
echo "=== EVD-1 required files exist ==="
test -f "$DOC" || { echo "FAIL: missing: $DOC"; exit 1; }
echo "OK: $DOC"
test -f "$INDEX" || { echo "FAIL: missing: $INDEX"; exit 1; }
echo "OK: $INDEX"

echo
echo "=== EVD-2 required tokens (rg hits) ==="
rg -n "knowledge_hot_core/knowledge_index\\.json" "$DOC" >/dev/null
rg -n "Index Schema" "$DOC" >/dev/null
rg -n "category: one of \\[outline, scene, revision, technique, knowhow\\]" "$DOC" >/dev/null
rg -n "Selection Input Allowlist" "$DOC" >/dev/null
rg -n "payload_v3\\.template_context" "$DOC" >/dev/null
rg -n "payload_v3\\.orchestrator_context" "$DOC" >/dev/null
rg -n "payload_v3\\.evaluator_context" "$DOC" >/dev/null
echo "OK: required tokens present"

echo
echo "=== EVD-3 forbidden tokens (must be 0 hits) ==="
FORBIDDEN='llm|openai|anthropic|writeback|mutate'
if rg -n --pcre2 "$FORBIDDEN" "$DOC"; then
  echo "FAIL: forbidden tokens found"
  exit 1
fi
echo "OK: forbidden tokens 0 hits"

echo
echo "PASS"
exit 0
