# Payload-level Caching & Reuse Spec v1 (NS-SE-010)

## 1. Scope & Non-goals
- 治理層說明，界定 payload_v3 快取/重用邊界；不改動現行 StoryEngine/Orchestrator/Evaluator 行為，不啟用任何實際快取機制。
- 與 payload_v3 SSOT（NS-SYS-903 / NS-WF-003 / storyengine_glue_spec.md）對齊；禁止引入新欄位或 schema 變更。
- 非 MVP 阻塞：不要求立即實作；僅提供治理準則供未來實作參考。

## 2. Cache Unit Definition
- Cache units 允許被考慮：`payload_v3` 整體、`template_context`、`worldbook_context`、`character_context`、`scenario_context`（含 material_groups 對應欄位）、`pattern_feature_context`。
- Cache units 禁止：`evaluator_context`、`orchestrator_context`（含 `decision_trace`、`warnings`、`iterations`、`auto_rag_trace`）、任何 debug/trace-only 區塊。
- Cacheable 單位為 read-only snapshot；不得對單一 slot 進行局部重寫或 merge。

## 3. Cache Key Construction (Verbatim Fields)
- Cache key 僅可由下列 deterministic verbatim 欄位組成（存在於 payload_v3 時才可用）：`project_id`, `novel_id`, `chapter_id`, `scene_type`, `template_id`, `template_version`。
- 禁止將 timestamps、random ids、非決定性來源（request ids、clock、runtime counters）寫入 cache key；缺省欄位不得以空值或推測填充。
- Cache key 應保持序與命名穩定；不得加入隱性 normalization 或 hashing 方案改變語義。

## 4. Invalidation Rules
- `evaluator_context` 變更（含分數/violations/suggested_edits） MUST 觸發相關 cache 單位失效，即使該區塊標記為非快取。
- `orchestrator_context.decision_trace` 任一變更或 append MUST 使同場景的 cache key 失效。
- 上游素材變更（material groups / `worldbook_context` / `character_context` / constraints） MUST 使對應單位與整體 payload_v3 失效；素材 freshness/budget 變化亦屬失效條件。
- 任何 payload_v3 slot reorder、template 或 scene_type 替換、或 template_version 更新 MUST 觸發整體 cache 失效。

## 5. Non-cacheable Fields (MUST NOT cache)
- `evaluator_context`
- `orchestrator_context.decision_trace`
- `orchestrator_context.warnings`
- 任何 debug / trace-only 欄位（含 iterations, auto_rag_trace, diagnostics, profiling, preview-only flags）

## 6. Determinism & Safety Guardrails
- 任何快取策略不得改變 payload_v3 的語義、欄位順序、list ordering 或資料完整性；快取 miss/ hit 結果須等價於直接重建 payload。
- 禁止 partial update / merge 行為（例如覆寫單一 context slot 並保留其他舊快取）；唯允許整體替換或整體失效。
- Cache read/write 不得產生額外 side effects（例如寫回 warnings、生成新 ids）；治理層僅允許純粹重用。

## 7. Future Implementation Notes (Non-binding)
- 實作需另開 Impl TaskCard；需涵蓋 cache 層責任邊界、TTL/eviction、observability（hit/miss/invalidations）與 rollback 機制。
- 選擇 cache backend 或序列化策略時 MUST 保持 payload_v3 slot 名稱與順序；禁止重新壓縮或重新排序 list。
- 若需增量 cache（例如分段存取 template_context），需先經治理層審核並更新本 Spec。

## Requirements
### Requirement: Cacheable-Units-Governance
StoryEngine / Orchestrator payload_v3 快取 MUST 限定於 `payload_v3` 整體與可快取子區塊（template_context / worldbook_context / character_context / scenario_context / pattern_feature_context），並禁止 cache evaluator_context 或 orchestrator_context 任何部分。

#### Scenario: Cache unit eligibility
- **GIVEN** 一個 candidate cache 計畫希望重用 payload_v3.template_context 或 payload_v3.worldbook_context
- **WHEN** 架構審查確認 cache 單位
- **THEN** template_context/worldbook_context 被視為可快取；任何涵蓋 evaluator_context 或 orchestrator_context.iterations 的方案 SHALL 被拒絕

### Requirement: Cache-Key-Composition
Cache key MUST 僅由 deterministic verbatim 欄位（project_id, novel_id, chapter_id, scene_type, template_id, template_version）組成，且不得使用 timestamps 或 runtime-derived ids。

#### Scenario: Invalid key components rejected
- **GIVEN** 工程師嘗試將 request_id 或 timestamp 納入 cache key
- **WHEN** 進行設計審查或實作代碼審核
- **THEN** 該 key 組成 SHALL 被判定為不合法並移除；僅允許 payload_v3 中存在的 deterministic 欄位

### Requirement: Invalidation-Triggers
Payload-level cache MUST 立即失效當 evaluator_context、orchestrator_context.decision_trace、或任何 material groups/worldbook/character 上游素材更新時；template_version 或 scene_type 變更亦須使整體 cache 失效。

#### Scenario: Evaluator signal invalidates cache
- **GIVEN** 同一 scene 的 payload_v3 已被快取
- **WHEN** evaluator_context.scene_scores 更新或 orchestrator_context.decision_trace 追加新 decision
- **THEN** 該 cache entry SHALL 被標記為失效並需重新構建 payload_v3 才能提供下游

### Requirement: Non-Cacheable-Fields-Protection
Systems MUST NOT 將 `evaluator_context`, `orchestrator_context.decision_trace`, `orchestrator_context.warnings`, 或任何 debug/trace-only 欄位寫入或讀出快取；若被誤用 MUST 拒絕或丟棄該快取。

#### Scenario: Prohibited fields detected
- **GIVEN** 一個 cache layer 嘗試儲存 orchestrator_context.warnings 以便重用
- **WHEN** 進行 cache write
- **THEN** 系統 SHALL 阻止該操作（或標記快取無效），並要求重新生成 payload_v3 而非重播警告內容

### Requirement: Determinism-Guardrail
任何 cache hit/miss MUST 產出與直接生成 payload_v3 等價的輸出；禁止 partial merge、重新排序或引入 side effects。

#### Scenario: Partial merge rejected
- **GIVEN** cache 層僅想從舊快取覆寫 template_context 而保留舊的 scenario_context
- **WHEN** 提交該變更進入治理審核
- **THEN** 方案 SHALL 被拒絕，並要求整體 payload_v3 失效與重建以維持語義一致與決定性

## Evidence Appendix — Payload v3 SSOT (Verbatim)
File: openspec/specs/story_engine/storyengine_glue_spec.md
Heading: ## 2. Payload v3 定義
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
