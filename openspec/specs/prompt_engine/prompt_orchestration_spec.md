# Prompt Orchestration Specification v1 (NS-PE-010)

## Purpose & Scope
- Establish the SSOT for PromptEngine prompt orchestration: how payload_v3 + Writing Knowledge Library (NS-SYS-906) + Orchestrator outputs (NS-RAG-018/019) are transformed into multi-block prompts for StoryEngine.
- Spec-only: no schema or API changes; defines prompt block taxonomy, slot mapping, precedence, deterministic knowledge injection, token budgeting, versioning/trace/debug contracts.
- Aligns with payload_v3 governance (NS-SYS-903/NS-WF-003), StoryEngine glue, Evaluator schema (NS-EVAL-001), Material Groups (NS-RAG-018), and Decision Trace (NS-RAG-019).

## Prompt Block Taxonomy (Prompt Family)
- **outline**: Plan/outline prompt that frames beats/emotional_valence and pattern_features; consumes template_context + orchestrator material groups.
- **scene_draft**: Primary generation prompt that grounds character/worldbook contexts and pattern_feature_context; may include knowledge-backed guardrails.
- **revision**: Rewrite prompt that applies evaluator_context findings plus knowledge guardrails for edits.
- **evaluator**: Prompt for evaluator models consuming evaluator_context seeds and template_context to score drafts.
- **debug**: Read-only block exposing prompt preview, slot sources, prompt_id/version, token counts, and the orchestrator_context.decision_trace reference for NS-PE-004/SE-006.

## Slot Mapping (payload_v3 → prompt slots)
- **template_context**: Injected into outline + scene_draft + evaluator + revision; carries `template_id`, `scene_type`, `beats[]`, `emotional_valence`, `pattern_features[]`, `quality_score`, `selection_reason`, `source_refs`.
- **pattern_feature_context**: Added to outline + scene_draft as explicit pattern cues; treated as immutable signals, not rewritten.
- **orchestrator_context (material groups)**: Material Groups from NS-RAG-018 map 1:1: `template_context`, `character_context`, `worldbook_context`, `prior_events`, `constraints`; available to outline + scene_draft + revision; `decision_trace` is referenced only at `orchestrator_context.decision_trace` for debug/evaluator lineage.
- **evaluator_context**: Consumed only when present by evaluator + revision blocks; uses canonical NS-EVAL-001 fields (overall_score, mode, scene_scores.{hook_strength, pacing_tightness, conflict_intensity, emotional_curve, clarity_coherence}).
- **material group: worldbook_context**: Grounding facts sourced via material groups (prompt metadata wrappers consumed via orchestrator_context; NOT asserted as payload_v3 slots here); shape remains defined upstream.
- **material group: character_context**: Persona/goals/conflicts/relationships provided via material groups (prompt metadata wrappers consumed via orchestrator_context; NOT asserted as payload_v3 slots here); preserve upstream order and provenance.

## Precedence & Merge Rules
- Slot precedence: `template_context` (authoritative structure) > `orchestrator_context` (material metadata, iterations) > `knowledge` (NS-SYS-906) > `defaults`.
- Character/worldbook material group conflicts: prefer `character_context` over template placeholders; prefer worldbook scoped facts over generic defaults; never mutate upstream payload fields.
- Pattern features: prefer `pattern_feature_context` > template_context.pattern_features; dedupe deterministically by lexical order.
- Constraints/guardrails: merge in order `system/default` → `template/worldbook` → `knowledge.guardrails`; dedupe and keep source_refs.

## Writing Knowledge Injection Rules (NS-SYS-906)
- Selection: filter KnowledgeEntry by `usage_tags` matching prompt family (outline|scene|revision) and `pattern_features` overlap with payload_v3; reject entries with guardrail violations per NS-SYS-906.
- Determinism: rank candidates lexicographically by `id`; cap per block (e.g., outline ≤3 items, scene_draft ≤5, revision ≤5); no sampling or synthesis.
- Payload mapping: inject `writing_moves` and `guardrails` as read-only prompt inserts; attach `knowledge_refs[]` (KnowledgeEntry ids) to debug metadata as internal prompt metadata (NOT a payload_v3 field); never invent new pattern_features or guardrails.
- Prohibitions: no speculative expansion beyond KnowledgeEntry content; no mutation of payload_v3 fields; omit injection entirely if no deterministic match.

## Versioning & Traceability
- Each block emits `prompt_id`, `prompt_family`, `prompt_version`, `payload_version` (e.g., v3), `template_id`, and `orchestrator_iteration` (if provided).
- Debug metadata MUST include `source_refs` for template/worldbook/character/knowledge items, a read-only reference to `orchestrator_context.decision_trace` when present, and `knowledge_refs[]` (prompt metadata only).
- Deterministic serialization: block list ordered outline → scene_draft → revision → evaluator → debug.

## Guardrails & Token Budget
- Budget target: define per-family ceilings (outline ≤X, scene_draft ≤Y, revision ≤Y, evaluator ≤Z); enforced before model call.
- Trimming order (deterministic): 1) drop optional `knowledge` inserts beyond caps; 2) prune `prior_events` beyond most recent N; 3) collapse `worldbook_context` to scoped entities/tags; 4) shorten `character_context` to in-scene characters; 5) finally truncate examples/rationales, never removing core `template_context` beats/valence unless explicitly degraded.
- Trimming records are emitted in debug block (`trim_log[]`) with counts and reasons; no sampling randomness.

## Debug/Preview Contract (NS-PE-004/SE-006 interface)
- Expose `block_list[]` containing: `block_type`, `prompt_id`, `prompt_version`, `prompt_family`, `payload_version`, `token_count`, `slots_used[]` (by slot name), `knowledge_refs[]` (prompt metadata), `orchestrator_context.decision_trace` reference, `trim_log`.
- Provide `final_prompt_preview` string built from concatenated blocks (excluding debug) with block boundaries marked; read-only, no extra schema.
- Include `model_target` and `orchestrator_iteration` when provided; omit if absent (no placeholder nulls).

## ADDED Requirements

### Requirement: PromptBlocks-Taxonomy
PromptEngine MUST emit the five prompt families (outline, scene_draft, revision, evaluator, debug) in deterministic order for payload_v3 consumption.

#### Scenario: Ordered prompt families emitted
- **GIVEN** payload_v3 with template_context and material groups
- **WHEN** PromptEngine orchestrates prompts
- **THEN** it SHALL emit blocks in order outline → scene_draft → revision → evaluator → debug, each labeled with `prompt_family` and `prompt_id`

### Requirement: Slot-Mapping-Correctness
Each prompt block SHALL consume only the mapped payload_v3 slots: template_context + pattern_feature_context + orchestrator material groups for outline/scene_draft; evaluator_context only for evaluator/revision; character_context/worldbook_context appear only via orchestrator material groups as prompt metadata wrappers (not new payload_v3 slots in this spec).

#### Scenario: Scene draft uses mapped slots
- **GIVEN** payload_v3 includes template_context, pattern_feature_context, and orchestrator material groups carrying character_context, worldbook_context, prior_events, and constraints
- **WHEN** the scene_draft block is assembled
- **THEN** it SHALL pull beats/emotional_valence/pattern_features from template_context, personas/goals from the character_context material group, scoped facts from the worldbook_context material group, constraints/prior_events from material groups, and SHALL NOT synthesize or rename slots

### Requirement: Slot-Precedence-Rules
Conflicting slot data MUST resolve via precedence: template_context > orchestrator_context > knowledge > defaults; character_context material group overrides template placeholders; pattern_feature_context overrides template_context.pattern_features.

#### Scenario: Persona conflict resolved deterministically
- **GIVEN** character_context sets a rivalry that differs from template_context placeholders and knowledge adds style guardrails
- **WHEN** prompts are assembled
- **THEN** PromptEngine SHALL keep character_context rivalry, retain template beats/valence, append knowledge guardrails after upstream constraints, and record the precedence decision in debug metadata

### Requirement: Knowledge-Injection-Deterministic
Knowledge injection SHALL follow NS-SYS-906: select entries by usage_tags/pattern_features match, sort by `id`, respect per-block caps, and forbid speculative expansion; non-matching knowledge results in zero injection.

#### Scenario: Deterministic knowledge selection
- **GIVEN** payload_v3 pattern_features match three scene KnowledgeEntry ids and none for revision
- **WHEN** prompts are built
- **THEN** scene_draft SHALL include up to the capped set ordered by id with `knowledge_refs` recorded; revision block omits knowledge entirely without inventing moves, and both blocks keep existing payload slots untouched

### Requirement: Token-Budget-Trim-Policy
PromptEngine MUST enforce deterministic trimming: remove excess knowledge inserts first, then prior_events, then scope worldbook/character context, while preserving template_context beats/valence; emit trim_log in debug.

#### Scenario: Token budget reached on scene draft
- **GIVEN** the scene_draft block exceeds its budget after adding worldbook_context and knowledge inserts
- **WHEN** trimming executes
- **THEN** it SHALL drop knowledge beyond the cap, prune prior_events to the most recent N, collapse worldbook_context to scoped entities, and keep template beats intact; trim_log records each removal

### Requirement: Versioning-Traceability
Each block MUST carry `prompt_id`, `prompt_family`, `prompt_version`, `payload_version`, and `source_refs`/`knowledge_refs`/a reference to `orchestrator_context.decision_trace` (when present) to enable replay/debug.

#### Scenario: Debug preview shows lineage
- **GIVEN** orchestrator_context.decision_trace and knowledge_refs exist
- **WHEN** debug block is emitted
- **THEN** it SHALL include the block list with prompt/version metadata, payload_version, the orchestrator_context.decision_trace reference, knowledge_refs, and token counts so NS-PE-004/SE-006 can preview or replay the exact prompt

### Requirement: Debug-Preview-Output
PromptEngine SHALL emit `block_list[]` and `final_prompt_preview` (concatenated non-debug blocks) for downstream preview tools; shapes are read-only and omit null placeholders.

#### Scenario: Preview consumer renders prompt
- **GIVEN** PromptEngine assembled outline, scene_draft, and revision blocks
- **WHEN** NS-PE-004 requests a preview
- **THEN** PromptEngine SHALL return block_list entries with block_type/slots_used/token_count plus a final_prompt_preview string matching the concatenated outline→scene_draft→revision content, without altering payload_v3 or adding new schema fields

## Prompt-Consumed Slot Subset (Not Full payload_v3 Inventory)
- **payload_v3 slots used by prompts (subset)**: template_context; toon_scene_structure; pattern_feature_context; orchestrator_context; evaluator_context. These slots are read-only; no aliases, reshaping, or synthesized carriers are permitted.
- **Material Group keys consumed via orchestrator_context (NS-RAG-018)**: template_context; character_context; worldbook_context; prior_events; constraints. These are distinct from payload_v3 slots and remain immutable prompt metadata wrappers aligned to existing payload_v3 content; this spec does not assert payload_v3.character_context/worldbook_context.

## Prompt Orchestration SSOT Rules (Reference-Only)
- Reference-only mapping: prompt families may read only the payload_v3 slots and material group keys listed above; no data movement, renames, or schema deltas are implied or allowed by this spec.
- decision_trace: PromptEngine may reference decision traces only at `orchestrator_context.decision_trace` for debug lineage; no fallback paths, copies, or alternative carriers are allowed.
- evaluator_context: Consumed only as provided in payload_v3 with `scene_scores.{hook_strength, pacing_tightness, conflict_intensity, emotional_curve, clarity_coherence}` plus required overall_score/mode; no aliasing, reshaping, or synthesis.
- Knowledge injection: PromptEngine/StoryEngine may inject `pattern_features` / `writing_moves` / `guardrails` with `knowledge_refs` (prompt metadata, not payload_v3 schema) only when deterministic matches exist per NS-SYS-906; default behavior is omission/exclusion when no match is present, and absence does not trigger fail-closed semantics beyond the NS-SYS-906 contract.
- Material groups: prompt assembly may reference the Material Group keys as immutable packaging of payload_v3 content; ordering and provenance stay identical to their payload sources; character/worldbook groups remain prompt metadata wrappers consumed via orchestrator_context and NOT asserted as payload_v3 slots.

## Forbidden List
- Any slot/key/carrier not listed in the slot inventory or Material Group keys above is forbidden for prompt orchestration.
- Explicitly forbidden: metadata.* carriers, top-level warnings fields, aliases/synonyms for the listed slots/keys, and any alternate path for decision_trace or evaluator_context.
- No new prompt slots or payload surfaces may be invented; orchestration is strict passthrough only.

## Evidence Appendix (Verbatim SSOT Excerpts)
[Evidence A]
File: openspec/specs/story_engine/storyengine_glue_spec.md
Heading: ## 2. Payload v3 定義
## 2. Payload v3 定義
- 治理澄清：payload_v3 為 StoryEngine 的主線權威 payload（governance-only），本澄清不引入任何 schema 變更。
- Payload v3 為 StoryEngine 治理層的現行主線語義（canonical payload semantics），所有上下游整合與回寫均以 payload_v3 為基準。
- `template_context`: 來自 Template Library/Orchestrator 的模板快照，包含 `template_id`, `scene_type`, `beats[]`, `emotional_valence`, `pattern_features[]`, `source_refs[]`, `quality_score`，並保留 version 與 selection_reason。
- `toon_scene_structure`: StoryEngine 的 TOON 視圖，用於表示當前場景的節點、角色線與衝突線；須附帶 `template_id`/`source_refs` 的鏈接與 node-level beats 對應。
- `pattern_feature_context`: CE 輸出的模式化訊號（hook/pacing/conflict motif/timeline anchors），並標記來源（RAG hits、模板、生成片段）與壓縮策略。
- `orchestrator_context`: RAG/Template Orchestrator 交換的運行時資料，含 `rag_hits`（id/snippet/score/source）、`template_candidates`（id/score/features）、`auto_rag_trace`（trigger_reason、迭代次數、選擇策略）以及裁剪後的 `merged_context` 摘要。
- `evaluator_context`: 預留與 NS-EVAL 系列的整合欄位，記錄 `scene_scores`, `rubric_refs`, `violations`, `suggested_edits`，並保留 CE/TOON/模板的引用以便二次生成或 QA。

[Evidence B]
File: openspec/specs/rag/material_grouping_spec.md
Heading: ### Canonical Groups (payload_v3 aligned)
### Canonical Groups (payload_v3 aligned)
- `template_context` — wraps payload_v3.template_context and orchestrator_context.template_candidates metadata.
- `character_context` — wraps payload_v3.character_context personas/goals/relationships with existing provenance (`source_refs`, `selection_reason`, timestamps).
- `worldbook_context` — wraps payload_v3.worldbook_context entities/relations/tags/scope/budget with existing provenance.
- `prior_events` — wraps payload_v3 history/orchestrator_context iterations (scene/event summaries) without renaming fields.
- `constraints` — wraps existing constraint-bearing payload fields (system/author/eligibility/style guardrails) exactly as provided.

[Evidence C]
File: openspec/specs/rag/orchestrator_trace_explain_spec.md
Heading: ### Authorized Attachment Slot (Frozen)
### Authorized Attachment Slot (Frozen)
- decision_trace MUST be attached only to `orchestrator_context.decision_trace` in the orchestration response shape (single SSOT path; no alternates).
- If `orchestrator_context.decision_trace` does not exist in the current response shape, NS-RAG-019-Impl MUST STOP and a separate schema delta is required before emitting decision_trace.

### Attachment Rules (Hard Constraints)
- decision_trace MUST be attached ONLY at `orchestrator_context.decision_trace`.
- decision_trace MUST NOT be attached under `iteration.inputs` (explicitly forbidden).

[Evidence D]
File: openspec/specs/eval/evaluator_v1_spec.md
Heading: ## Delta v1 — evaluator_context Canonical Schema (Frozen)
## Delta v1 — evaluator_context Canonical Schema (Frozen)
- Canonical source for `evaluator_context` (snake_case) across Evaluator, StoryEngine, Orchestrator, Revision Advisor, and Debug Glue; the name MUST NOT be aliased (e.g., eval_context/evaluation_context are invalid).
- Canonical dimension set is fixed to {hook, pacing, conflict, emotion, clarity} realized as `scene_scores.{hook_strength, pacing_tightness, conflict_intensity, emotional_curve, clarity_coherence}`. All five dimension objects are REQUIRED and each MUST contain `score` and `rationale`; `evidence` is OPTIONAL and MAY be empty.
- Required top-level fields: `overall_score`, `mode`, and `scene_scores` containing the five canonical dimensions. Optional fields (`warnings`, `rubric_refs`, `suggested_edits`, `inputs_used`) MAY be omitted or empty without violating the contract.
- Unknown field rule (frozen): consumers MUST ignore unknown future fields while preserving canonical fields; producers MAY add optional fields but MUST NOT rename or drop canonical ones.
- Canonical structure (JSON-like, snake_case):

[Evidence E]
File: openspec/specs/system/writing_knowledge_library_spec.md
Heading: ### Requirement: KnowledgeLibrary-PromptIntegration
### Requirement: KnowledgeLibrary-PromptIntegration
PromptEngine / StoryEngine MUST 能檢索並注入知識庫節點到生成 payload，維持與 Template Builder v2 的欄位對齊（pattern_features / writing_moves / guardrails），並在 prompt metadata 中保留 `knowledge_refs` 以便追蹤。

#### Scenario: Prompt payload carries knowledge lineage
- **WHEN** PromptEngine 構建生成請求
- **THEN** 它 SHALL 注入與場景/模板匹配的 knowledge nodes，將 guardrails / writing_moves 以可執行提示或系統指令形式嵌入，並保留 `knowledge_refs` 供 StoryEngine 與 Evaluator 後續使用
