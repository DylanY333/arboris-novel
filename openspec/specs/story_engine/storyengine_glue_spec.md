# StoryEngine Glue Specification v1

## 1. 目標與範圍
- 定義 StoryEngine Payload v3 的結構化膠水層，統一 CE（Context Engineering）、TOON、Template Library、Orchestrator v2/v3 與 Evaluator（NS-EVAL 系列）的資料交換界面。
- 覆蓋五層主軸：模板 → 場景取材 → 寫作決策 → 評估回寫，確保上下游元數據在 payload 中可追蹤、可裁剪、可重用。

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

## 3. Auto-RAG（NS-WF-002 對齊）
- Trigger 條件：缺少 `template_context`、`pattern_feature_context` 過期、`evaluator_context` 指示品質不足、或場景類型與現有模板不匹配時自動啟動。
- 流程：StoryEngine 先評估已有上下文 → 觸發 Orchestrator v2 查詢（scene_type 為主鍵，pattern_features 為 rerank/過濾）→ 產出模板與 RAG 摘要 → 更新 `template_context` / `pattern_feature_context` → 回寫 `auto_rag_trace` 至 `orchestrator_context`。
- 後處理：若 Evaluator 提供負面信號，Orchestrator v3 可進行第二輪查詢/重排，並將迭代紀錄與取樣結果追加至 `orchestrator_context.iterations[]`。

## 4. Orchestrator v2/v3 整合點
- v2：單輪查詢 + 模板選型，輸入 `scene_type`、可選 `pattern_features`，輸出模板快照與 RAG 摘要；StoryEngine 將其直接注入 `template_context` 與 `pattern_feature_context`。
- v3：支援多輪查詢、評估回饋與增量裁剪；接受 `evaluator_context`/`auto_rag_trace` 作為重排訊號，並輸出 `iterations[]`（每輪的 hits/templates/merged_context 版本）供 StoryEngine 決策或回滾。

## ADDED Requirements
### Requirement: Payload-v3-Glue-Structure
StoryEngine Payload v3 MUST 同時攜帶 `template_context`, `toon_scene_structure`, `pattern_feature_context`, `orchestrator_context`, `evaluator_context`，並保持欄位互引用（template_id/source_refs/feature 標記）以支援生成、裁剪與評估的可追蹤性。

#### Scenario: Payload assembled with linked contexts
- **WHEN** StoryEngine 準備生成或續寫場景
- **THEN** 它 SHALL 建構 Payload v3，確保 TOON 節點引用所選模板與 pattern_features，並將 orchestrator/evaluator 的元數據一併寫入以便後續診斷或重放

### Requirement: Auto-RAG-NS-WF-002
StoryEngine MUST 依 NS-WF-002 觸發 Auto-RAG：在缺失模板、模式特徵過期或評估品質不足時，呼叫 Orchestrator 取得模板與 RAG 摘要，並將 trigger_reason、retrieval inputs/outputs、裁剪後上下文記錄於 `orchestrator_context.auto_rag_trace`。

#### Scenario: Auto-RAG enriches missing template context
- **WHEN** Payload v3 缺少有效的 `template_context` 或 pattern_features 被標記為 stale
- **THEN** StoryEngine SHALL 觸發 Orchestrator 查詢並回寫 `template_context` 與 `pattern_feature_context`，同時在 auto_rag_trace 紀錄觸發原因與選型依據，供後續評估或重試

### Requirement: Orchestrator-v2-Integration
StoryEngine MUST 支援 Orchestrator v2 的單輪查詢整合：以 `scene_type`（必填）與 `pattern_features`（選填）發出請求，接收模板與 RAG 摘要，並將 selection_reason/score 注入 `template_context` 與 `orchestrator_context`。

#### Scenario: v2 query populates payload
- **WHEN** StoryEngine 需要基於場景職責取得模板
- **THEN** 它 SHALL 使用 scene_type 啟動 Orchestrator v2 查詢，將回傳的模板快照與 RAG 摘要寫入 payload，並保留 selection_score 與 source_refs 以支持後續決策

### Requirement: Orchestrator-v3-Integration
StoryEngine MUST 支援 Orchestrator v3 的多輪/迭代模式：允許 v3 接收 `evaluator_context` 與上一輪 `auto_rag_trace`，進行重排或補檔，並將每輪結果追加到 `orchestrator_context.iterations[]` 供決策與回滾。

#### Scenario: v3 reranks after evaluator feedback
- **WHEN** Evaluator 在前一輪生成後標記 pacing/consistency 問題
- **THEN** StoryEngine SHALL 將該評估訊號與上一輪 hits/templates 傳給 Orchestrator v3，接受新的排序或補充內容，並在 iterations[] 中保留每輪的輸入/輸出版本

### Requirement: Evaluator-Context-Reservation
StoryEngine Payload v3 MUST 保留 `evaluator_context` 以存放 NS-EVAL（scene_evaluator_spec 等）輸出的 `scene_scores`, `violations`, `suggested_edits`，並確保評估訊號可回溯至相關的 template_context/TOON nodes/pattern_features。

#### Scenario: Evaluator feedback loops into payload
- **WHEN** 評估流程完成並提供場景品質分數或問題標記
- **THEN** StoryEngine SHALL 寫入 evaluator_context，對應到受影響的 template_id/TOON nodes/feature 標籤，使後續生成或 Orchestrator v3 重排時能引用該評估訊號

## Evidence Appendix — Payload v3 SSOT (Verbatim)
[Evidence A]
File: openspec/specs/workflow/author_scenario_flow_spec.md
Heading: ## 3. Data Flow (WritingDesk → Orchestrator → StoryEngine)
- WritingDesk emits the author’s intent (selected outline node/scene, desired scene_type, optional filters) to Orchestrator v1.
- Orchestrator queries Template Library by scene_type (+pattern_features filters) and returns `template_context` (TOON beats, emotional_valence, pattern_features, source_refs, quality_score) plus CE bundles (pattern_features, condensed summaries) and grouped materials.
- WritingDesk renders the returned template view, groups, and CE tags; author may accept/pin selections or request refresh/rerank.
- On commit, Orchestrator assembles `payload_v3` for StoryEngine with:
  - `scene_type` and `template_context` (from Template Library/TOON)
  - `material_groups` mapped into a `scenario_context` block with source_refs
- CE-compressed `merged_context` (characters → world rules → RAG summaries → CITAF cues) per context_engineering_spec
- `pattern_features` surfaced both at top-level and per-beat for template alignment
- `evaluator_context` reserved for NS-EVAL/scene_evaluator_spec interoperability
- StoryEngine consumes payload_v3, generates or revises the scene, and emits outputs (story text, TOON-aligned view, evaluator_context) that WritingDesk can render or loop back for retries.
Validation command:
openspec validate --strict

## Evidence Appendix (Verbatim)
File: openspec/specs/story_engine/storyengine_glue_spec.md
Heading: ## 2. Payload v3 定義
Excerpt:
## 2. Payload v3 定義
- 治理澄清：payload_v3 為 StoryEngine 的主線權威 payload（governance-only），本澄清不引入任何 schema 變更。
- Payload v3 為 StoryEngine 治理層的現行主線語義（canonical payload semantics），所有上下游整合與回寫均以 payload_v3 為基準。
- `template_context`: 來自 Template Library/Orchestrator 的模板快照，包含 `template_id`, `scene_type`, `beats[]`, `emotional_valence`, `pattern_features[]`, `source_refs[]`, `quality_score`，並保留 version 與 selection_reason。
- `toon_scene_structure`: StoryEngine 的 TOON 視圖，用於表示當前場景的節點、角色線與衝突線；須附帶 `template_id`/`source_refs` 的鏈接與 node-level beats 對應。
- `pattern_feature_context`: CE 輸出的模式化訊號（hook/pacing/conflict motif/timeline anchors），並標記來源（RAG hits、模板、生成片段）與壓縮策略。
- `orchestrator_context`: RAG/Template Orchestrator 交換的運行時資料，含 `rag_hits`（id/snippet/score/source）、`template_candidates`（id/score/features）、`auto_rag_trace`（trigger_reason、迭代次數、選擇策略）以及裁剪後的 `merged_context` 摘要。
- `evaluator_context`: 預留與 NS-EVAL 系列的整合欄位，記錄 `scene_scores`, `rubric_refs`, `violations`, `suggested_edits`，並保留 CE/TOON/模板的引用以便二次生成或 QA。
