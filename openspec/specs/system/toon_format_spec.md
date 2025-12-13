# TOON Format Spec v1

## 1. 目標

TOON 作為「結構化故事單元」的描述格式，統一 Template Library、StoryEngine Payload 視圖，以及 Context Inspector 的可視化輸出，確保跨模組的場景/角色/衝突資訊能以一致的欄位與結構傳遞。

## Cross-Spec Compliance
- 本文件為 Unified Upstream Contract（`openspec/specs/system/cross_spec_governance_spec.md`）中的 TOON 構面；`scene_type`、`beats[]`、`emotional_valence`、`pattern_features[]`、`source_refs[]`、`template_id` 鏈結等欄位為 canonical 來源。
- 下游 Template Library / StoryEngine / Evaluator / Context Inspector 在引用 TOON 結構時 MUST 對齊 cross_spec_governance_spec.md 的 canonical 定義與命名，不得修改大小寫或另起別名。

## 2. Template Library TOON Schema

### Requirement: TOON-SceneTemplate-Schema

Template Library MUST represent 每個場景模板為 TOON 結構，至少包含：`scene_type`（敘事功能，如 setup/reveal）、`beats[]`（依序的節拍，含 intent/outcome 或 narrative label）、`emotional_valence`（情緒走勢或區間）、`pattern_features[]`（如伏筆/反轉/瓶頸等標記），以及 `source_refs[]`（原始典範或素材出處）。

#### Scenario: Template is persisted as TOON document
- GIVEN 一個新的場景模板需要入庫
- WHEN Template Library 存儲該模板
- THEN 它 SHALL 以 TOON JSON 物件保存上述欄位（缺一不可），並允許附加作者自定的 metadata（不破壞核心欄位）

#### Scenario: Template retrieval exposes TOON structure
- GIVEN 任意模板被查詢或被評估流程引用
- WHEN Template Library 輸出該模板
- THEN 返回值 SHALL 是符合 TOON-SceneTemplate-Schema 的結構，維持 beats 順序與情緒/模式標記供 Evaluator 和 StoryEngine 後續使用

## 3. StoryEngine TOON Payload 視圖

### Requirement: TOON-Story-Payload-View

StoryEngine（未來版本）MUST 提供 TOON 視圖來表示故事節點、角色線、衝突線與其與模板的對應，並保持可追溯到 Template Library 的 template_id 或 source_refs。

#### Scenario: Story payload exports TOON view
- GIVEN StoryEngine 為任務生成/更新故事節點
- WHEN 下游需要結構化檢視（e.g., 評估、可視化、版本比對）
- THEN StoryEngine SHALL 匯出包含 scene nodes、character arcs、conflict threads 的 TOON 視圖，每個 node 具備 template linkage（scene_type、beats、emotional_valence、pattern_features、source_refs）

## 4. Context Inspector TOON View

### Requirement: TOON-ContextInspector-View

Context Inspector MUST 將 merged context（模板引用、即時生成內容、外部提示）映射成 TOON 結構，供作者或 QA 以 TOON 圖/樹的模式檢視。

#### Scenario: Merged context is rendered as TOON graph
- GIVEN RAG/生成流程匯總的上下文（多個來源、多段節拍）
- WHEN Context Inspector 需要展示該上下文
- THEN 它 SHALL 以 TOON nodes/edges 呈現（保持 beats 順序、情緒走勢與 pattern_features 標記），並標出 source_refs 以追溯來源

## 5. 與 Template / Evaluator 的關聯

### Requirement: Template-and-Evaluator-TOON-Alignment

Template Library 與 Evaluator 在需要結構化資料時 MUST 以 TOON spec 為唯一依據；任何結構校驗、評分或相似度計算 SHOULD 直接使用 TOON 欄位與版本定義。

#### Scenario: Evaluator validates against TOON schema
- GIVEN Evaluator 需要對場景或故事節點進行品質評估
- WHEN 它接收 Template Library 或 StoryEngine 的資料
- THEN 它 SHALL 先依 TOON-SceneTemplate-Schema / TOON-Story-Payload-View 驗證欄位與完整性，並依此計算結構與敘事品質分數
