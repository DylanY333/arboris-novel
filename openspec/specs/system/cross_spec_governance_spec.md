# Cross-Spec Governance Spec v1

本文件定義 Context Engineering（CE）、TOON Format、System Soul 之間的跨規格治理層，確立三者作為下游模組（Pattern、Template、Orchestrator、StoryEngine、Evaluator）的唯一上游依據。

## Unified Upstream Contract（CE + TOON + Soul）
- **Context Engineering（NS-SYS-901）**：負責產出高訊號的 `context bundle` / `merged_context`，提供摘要、`pattern_features`、`hook/pacing/conflict` 訊號與來源追蹤，作為後續模板與決策的素材入口。
- **TOON Format（NS-SYS-902）**：提供故事結構的 canonical 框架（`scene_type`、`beats[]`、`emotional_valence`、`pattern_features[]`、`source_refs`、模板鏈結），作為 Template Library、StoryEngine、可視化的結構化介面。
- **System Soul（NS-SYS-905）**：定義使命鏈路（Data→Template→取材→決策→評估→修訂）、層級邊界與 roadmap guardrails，提供決策與評估的目標、邊界與責任分層。
- **Downstream contract**：Pattern / Template / Orchestrator / StoryEngine / Evaluator 在引用上游訊號時 MUST 僅使用以上三份 spec 中的 canonical 欄位與語意，不得自創別名或衍生欄位。

## 五層主軸對應表（Data→Template→取材→決策→評估→修訂）
| Layer | 角色 / 任務 | CE 對應 | TOON 對應 | Soul 對應 | 下游契約 |
| --- | --- | --- | --- | --- | --- |
| Data | 素材收集、分段、索引 | `context bundle` 來源、檢索摘要、`pattern_features` 抽取 | 來源在 `source_refs` 中保留，可回溯模板來源 | Mission chain 的 Data layer、Boundary guards（Ingest/Extract） | 不可跳過 ingest / extract；資料欄位名稱沿用 CE |
| Template | 模板定義、版本管理 | `merged_context` 為模板輸入；維持 CE tags、slots | `scene_type`、`beats[]`、`emotional_valence`、`pattern_features[]` 為模板主體 | Soul Template layer、Material alignment 規則 | Template 庫 MUST 直接引用 TOON canonical 欄位 |
| 取材（Context/Pattern） | 挑選素材、對齊模式 | CE `pattern_features`、`hook/pacing/conflict` 訊號 | `beats` 對應取材段落；`source_refs` 追蹤 | Soul Orchestration layer、Boundary: Orchestrate 不可繞過 | Orchestrator 取材輸入 MUST 來自 CE；結構映射 TOON |
| 決策（Orchestrator） | 路由、模板選擇、prompt 編排 | 使用 CE slots / tags 決策 | 套用選定模板的 TOON 結構 | Soul Orchestration layer 的 routing、guardrails | 決策紀錄需可回溯至 CE/TOON/Soul 層 |
| 評估 | 品質評估、信號回寫 | 評分基於 CE `hook/pacing/conflict` 訊號 | 比對 TOON `beats`、`emotional_valence`、`pattern_features` | Soul Evaluator layer、Roadmap guardrails | Evaluator MUST 回寫與 CE/TOON/Soul 對齊的欄位 |
| 修訂 | 根據評估回寫、更新模板/素材 | 更新 CE 摘要 / features / slots | 更新 TOON 結構（保持 canonical 欄位） | Soul feedback loop（目的鏈閉環） | 修訂 MUST 透過 CE/TOON canonical 欄位傳遞 |

## Canonical References（下游必用欄位）
- **CE canonical fields**：`context bundle`、`merged_context`、`pattern_features`（含 entities/timeline/conflict）、`hook/pacing/conflict signals`。
- **TOON canonical structures**：`scene_type`、`beats[]`（intent/outcome 或 narrative label 序列）、`emotional_valence`、`pattern_features[]`、`source_refs[]`、模板/場景 `template_id` linkage（StoryEngine/Template Library 間）、角色/衝突線的 TOON 視圖。
- **System Soul canonical signals**：mission chain（Data→Template→取材→決策→評估→修訂）層級、`Soul Boundaries`（Ingest/Extract/Orchestrate/Evaluate）、`Soul FiveLayers`（Data/Template/Orchestration/StoryEngine/Evaluator）、`Material Alignment` 分類、`Roadmap Guardrails` 作為決策/評估的約束。
- **命名約束**：下游 spec 提及以上欄位時 MUST 使用此處 canonical 名稱及語意，不得替換、縮寫或新增別名。

## Cross-Spec Consistency Rules
- **Schema consistency**：同一語意（如 `beats`、`pattern_features`、`hook/pacing/conflict signals`、`source_refs`）在 CE/TOON/Soul 映射時名稱/型別 MUST 保持一致；不允許為相同意義引入新名稱。
- **Naming consistency**：核心名詞（CE slot、CE tag、TOON beat、TOON scene_type、Soul layer/guardrail）大小寫與複數形式 MUST 與各原始 spec 一致。
- **Data flow consistency**：資料流 MUST 按 Data→Template→取材→決策→評估→修訂 順序，對應 CE→TOON→Soul→下游模組，禁止跳層或平行定義替代欄位。
- **Traceability**：任一下游產物（模板輸出、決策 log、評估報告） MUST 可回溯到 CE `context bundle`/`merged_context` 來源、TOON `template_id`、Soul layer/guardrail，確保審計與修訂可行。
- **Change propagation**：CE/TOON/Soul 欄位調整 MUST 先在本文件記錄 impact，再同步到各下游 spec，避免局部更新造成語意漂移。

## Requirements & Scenarios
### Requirement: Cross-Spec-CE-Field-Canonical
#### Scenario: Downstream uses CE canonical field
- GIVEN 一個下游 spec 需要引用 CE 中的某個欄位（例如 `pattern_features` 或 `merged_context`）
- WHEN 該 spec 定義或使用該欄位
- THEN 它 MUST 使用本文件列出的 canonical 名稱與語意，不得改名或拆分為新欄位。

### Requirement: Cross-Spec-TOON-Structure-Canonical
#### Scenario: TOON structure consumed downstream
- GIVEN Template Builder v2 或 StoryEngine 需要引用 TOON 故事結構
- WHEN 定義 `beats` / `scene_type` / `emotional_valence` / `pattern_features` 或 `template_id` 鏈結
- THEN MUST 對齊本文件列出的 TOON canonical 結構與欄位名稱。

### Requirement: Cross-Spec-Soul-Decision-Contract
#### Scenario: Soul signals drive routing or evaluation
- GIVEN Orchestrator 或 Evaluator 需要使用 System Soul signals
- WHEN 讀取使命鏈路、層級邊界、guardrails 或五層主軸的責任分工
- THEN MUST 使用本文件標定的 canonical 字段與語意，並標示所屬 Soul layer。

### Requirement: Five-Layers-Alignment
#### Scenario: New downstream spec aligns to layers
- GIVEN 一個新下游模塊 spec 定義其 Data→Template→Decision→Evaluation 流程
- WHEN 該 spec 對齊 CE/TOON/Soul
- THEN MUST 明確映射至本文件的五層表，並禁止繞過或重新定義任一層的欄位/名稱。

### Requirement: Cross-Spec-Change-Process
#### Scenario: Upstream change propagates downstream
- GIVEN 任意未來對 CE/TOON/Soul schema 或命名的變更
- WHEN 需要更新下游 spec
- THEN MUST 先在本文件記錄 impact 與 canonical 名稱，再由各下游 spec 依序提交對應 Delta。
