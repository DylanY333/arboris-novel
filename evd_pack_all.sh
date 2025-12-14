#!/usr/bin/env bash
set -euo pipefail

echo "================ EVD-A (payload_v3 slots) ================"
A_FILE="openspec/specs/story_engine/storyengine_glue_spec.md"
A_LINE="$(grep -n '^## 2\. Payload v3 定義$' "$A_FILE" | head -n1 | cut -d: -f1)"
echo "File: $A_FILE"
sed -n "${A_LINE},$((A_LINE+11))p" "$A_FILE"
echo

echo "================ EVD-B (material groups keys/order) ======="
B_FILE="openspec/specs/rag/material_grouping_spec.md"
B_LINE="$(grep -n '^## Canonical Material Groups (payload_v3 aligned)$' "$B_FILE" | head -n1 | cut -d: -f1)"
echo "File: $B_FILE"
sed -n "${B_LINE},$((B_LINE+11))p" "$B_FILE"
echo

echo "================ EVD-C (decision_trace carrier) ==========="
C_FILE="openspec/specs/rag/orchestrator_trace_explain_spec.md"
C_LINE="$(grep -n '^## Delta v1 — Decision Trace Attachment Slot (SSOT)$' "$C_FILE" | head -n1 | cut -d: -f1)"
echo "File: $C_FILE"
sed -n "${C_LINE},$((C_LINE+11))p" "$C_FILE"
echo

echo "================ EVD-D (clarity_coherence) ================"
D_FILE="openspec/specs/eval/evaluator_v1_spec.md"
D_LINE="$(grep -n '^## Delta v1 — evaluator_context Canonical Schema (Frozen)$' "$D_FILE" | head -n1 | cut -d: -f1)"
echo "File: $D_FILE"
sed -n "${D_LINE},$((D_LINE+11))p" "$D_FILE"
echo

echo "================ EVD-E (consume-only policy) =============="
E_FILE="openspec/specs/system/writing_knowledge_library_spec.md"
E_LINE="$(grep -n '^## Delta — PromptEngine / StoryEngine Consume-Only Policy (Frozen)$' "$E_FILE" | head -n1 | cut -d: -f1)"
echo "File: $E_FILE"
sed -n "${E_LINE},$((E_LINE+11))p" "$E_FILE"
echo

echo "================ VALIDATION ==============================="
echo "openspec validate --strict"
