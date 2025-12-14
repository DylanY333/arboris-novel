# Scenario History SSOT (Read-Only Governance)

## Scope & Non-Goals
- Scenario History is a governance-only, read-only view over previously generated payloads so future rollback/revision planning can follow canonical lineage without inventing new data carriers.
- Scope is limited to referencing existing SSOT identifiers and payload snapshots; NO schema/API/storage/cache/write-back/merge/UI behaviors are introduced.
- Explicitly out of scope: database retention, cache invalidation, persistence tiers, diffing/merge policies, UI affordances, revision algorithms, or timeline reconciliation semantics.
- No semantic reshaping of `payload_v3`, `orchestrator_context`, or `evaluator_context` is permitted; Scenario History strictly points to what upstream modules already emit.

## Minimal History Entry (Read-Only)
Scenario History entries SHALL contain only the canonical identifiers and references listed below; no aliases or synthesized fields are allowed.

### Identity References (verbatim fields)
- `project_id`
- `novel_id`
- `chapter_id`
- `scene_type`
- `request_id`

### Content References (reference-only)
- `payload_v3` snapshot reference: immutable pointer to the canonical scene payload as emitted; Scenario History does NOT duplicate, subset, or edit the snapshot and readers must follow upstream slot semantics directly.
- `orchestrator_context.decision_trace` reference: optional and read-only; when present, the trace is accessed strictly at this SSOT path without copies, truncation, or alternate carriers.
- `evaluator_context.scene_scores.{hook_strength, pacing_tightness, conflict_intensity, emotional_curve, clarity_coherence}`: five canonical dimensions referenced exactly as published; Scenario History never references any other evaluator_context slots, even if upstream payloads provide them, and relies exclusively on these canonical paths.
- No other identifiers or content slots are introduced; the reference set listed above is the complete minimal entry for governance/rollback reasoning.

## Relationship to Existing SSOT
- **History ≠ `payload_v3`:** Scenario History never replaces or reshapes `payload_v3`; it remains a read-only pointer layer (`payload_v3` is still the canonical payload describing full scene structure and provenance).
- **History does not mutate or write back:** Consumers may traverse entries to audit lineage, but MUST NOT mutate, persist, or merge altered snapshots through this spec; any persistence strategy requires a separate architect delta.
- **History is an ordered time-series reference only:** Entries follow existing timestamps/ordering metadata embedded in the referenced payload or orchestrator contexts, and the spec defines no new sequencing fields or retention rules.
- `payload_v3` references remain semantic source-of-truth: Scenario History cannot rename slots, coerce formats, or synthesize summaries; consumers must dereference the payload as-is and rely on the upstream slot semantics already defined.
- `orchestrator_context.decision_trace` is only referenced, never relocated; downstream explainability surfaces continue to depend on NS-RAG-019 for the carrier and determinism rules.
- Evaluator interpretation relies exclusively on the five enumerated `scene_scores` keys; no semantic transforms (averaging, rank changes, aliasing) are permitted when traversing Scenario History.

## Evidence Gate
- Every token, slot, or path referenced in this spec MUST be directly evidenced by the SSOT sources listed in the Evidence Appendix; no fallback, alias, or derived field is permitted.
- Scenario History consumers SHALL treat these references as consume-only pointers; introducing new carriers, storage, or lifecycle semantics exceeds this spec and requires an architect-level update.

## Evidence Appendix (Verbatim SSOT Excerpts)

### Evidence A — payload_v3 slots
File: openspec/specs/story_engine/storyengine_glue_spec.md
## 2. Payload v3 定義
- 治理澄清：payload_v3 為 StoryEngine 的主線權威 payload（governance-only），本澄清不引入任何 schema 變更。
- Payload v3 為 StoryEngine 治理層的現行主線語義（canonical payload semantics），所有上下游整合與回寫均以 payload_v3 為基準。
- `template_context`: 來自 Template Library/Orchestrator 的模板快照，包含 `template_id`, `scene_type`, `beats[]`, `emotional_valence`, `pattern_features[]`, `source_refs[]`, `quality_score`，並保留 version 與 selection_reason。
- `toon_scene_structure`: StoryEngine 的 TOON 視圖，用於表示當前場景的節點、角色線與衝突線；須附帶 `template_id`/`source_refs` 的鏈接與 node-level beats 對應。
- `pattern_feature_context`: CE 輸出的模式化訊號（hook/pacing/conflict motif/timeline anchors），並標記來源（RAG hits、模板、生成片段）與壓縮策略。
- `orchestrator_context`: RAG/Template Orchestrator 交換的運行時資料，含 `rag_hits`（id/snippet/score/source）、`template_candidates`（id/score/features）、`auto_rag_trace`（trigger_reason、迭代次數、選擇策略）以及裁剪後的 `merged_context` 摘要。
- `evaluator_context`: 預留與 NS-EVAL 系列的整合欄位，記錄 `scene_scores`, `rubric_refs`, `violations`, `suggested_edits`，並保留 CE/TOON/模板的引用以便二次生成或 QA。
- Governance note: payload_v3 is the canonical payload version consumed by modules today (governance-only; no schema change implied).
- 本段僅重申現行 payload_v3 流程，無需調整上下游行為。
- This section does not introduce new required fields or require implementation changes.

### Evidence B — evaluator_context scene scores
File: openspec/specs/eval/evaluator_v1_spec.md
## Delta v1 — evaluator_context Canonical Schema (Frozen)
- Canonical source for `evaluator_context` (snake_case) across Evaluator, StoryEngine, Orchestrator, Revision Advisor, and Debug Glue; the name MUST NOT be aliased (e.g., eval_context/evaluation_context are invalid).
- Canonical dimension set is fixed to {hook, pacing, conflict, emotion, clarity} realized as `scene_scores.{hook_strength, pacing_tightness, conflict_intensity, emotional_curve, clarity_coherence}`. All five dimension objects are REQUIRED and each MUST contain `score` and `rationale`; `evidence` is OPTIONAL and MAY be empty.
- Required top-level fields: `overall_score`, `mode`, and `scene_scores` containing the five canonical dimensions. Optional fields (`warnings`, `rubric_refs`, `suggested_edits`, `inputs_used`) MAY be omitted or empty without violating the contract.
- Unknown field rule (frozen): consumers MUST ignore unknown future fields while preserving canonical fields; producers MAY add optional fields but MUST NOT rename or drop canonical ones.
- Canonical structure (JSON-like, snake_case):

### Evidence C — orchestrator_context.decision_trace carrier
File: openspec/specs/rag/orchestrator_trace_explain_spec.md
## Delta v1 — Decision Trace Attachment Slot (SSOT)

### Authorized Attachment Slot (Frozen)
- decision_trace MUST be attached only to `orchestrator_context.decision_trace` in the orchestration response shape (single SSOT path; no alternates).
- If `orchestrator_context.decision_trace` does not exist in the current response shape, NS-RAG-019-Impl MUST STOP and a separate schema delta is required before emitting decision_trace.

### Attachment Rules (Hard Constraints)
- decision_trace MUST be attached ONLY at `orchestrator_context.decision_trace`.
- decision_trace MUST NOT be attached under `iteration.inputs` (explicitly forbidden).
- decision_trace MUST NOT be attached at any other path; no fallback slot or secondary location is permitted.
- When trace is disabled, the response MUST NOT change: no new fields, empty objects, or null placeholders are emitted.
- When trace is enabled, decision_trace appears only at `orchestrator_context.decision_trace` and nowhere else in the response.
