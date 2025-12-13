# TOON Format Spec v1

## 1. 目標

TOON 作為「結構化故事單元」的描述格式，統一 Template Library、StoryEngine Payload 視圖，以及 Context Inspector 的可視化輸出，確保跨模組的場景/角色/衝突資訊能以一致的欄位與結構傳遞。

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

## 6. Canonical Field Mapping（NS-SYS-902-Delta）

此區段為 Template Builder v2（NS-RAG-045）、Pattern Miner / Scene Beat Extractor（NS-RAG-040/043）、Conflict Detector + Ruleset（NS-RAG-044/044-B）、Orchestrator v3（NS-RAG-015）對齊的權威欄位映射。任何欄位新增或語意變更 MUST 先透過 Architect Spec Delta 同步更新本節與對應上游 spec。

### Beats（對齊 NS-RAG-043）
- Canonical beat taxonomy = `["setup", "escalation", "midpoint", "crisis", "payoff"]`，全小寫且保持 narrative 順序。禁止使用 alias/slash（例如 midpoint-turn、crisis-drop）作為欄位值。
- Template Builder v2 / Pattern Miner / Orchestrator v3 在產出或消費 beats 時 MUST 僅使用此集合；若缺失 beats，需以 degraded/gate 記錄，而非創造新名稱。
- 若未來需增補 beats，必須先更新 NS-RAG-043，再以 Architect Spec Delta 更新本節。

### Emotional Valence（canonical enum）
- Canonical enum = `["rise", "fall", "rise-fall"]`：
  - rise：情緒張力由低到高上升。
  - fall：情緒張力由高往低下降或釋放。
  - rise-fall：情緒先提升後下降（含崩落或收束）。
- Template Builder v2 / Pattern Miner / Orchestrator v3 MUST 僅輸出/消費上述三值；任何 flat/unknown 類值需在生成端映射為最接近的 canonical 值或標記 degraded，禁止直接寫入非 canonical 枚舉。
- 新增情緒標籤需經 Architect Spec Delta 並同步更新 TOON Spec。

### Conflict Pattern（對應 NS-RAG-044 / 044-B）
- TOON.`conflict_pattern.type` MUST 映射至 NS-RAG-044-B 的受控 taxonomy：`character-vs-character`、`character-vs-self`、`character-vs-environment/force`、`character-vs-system/institution`、`power-imbalance`、`threat-counteraction chain`。
- TOON.`conflict_pattern.features`/`pattern_features` MUST 直接引用 044-B 的 rule_evaluations/pattern_features（含 ruleset_version/weight_profile/gate_state），不得添加未定義的 conflict 類型或自訂欄位。
- Orchestrator v3 與 Template Builder v2 在序列化/反序列化 conflict_features 時，需保持 `type ↔ conflict_category`、`features ↔ rule_evaluations` 的一一對應，任何新類型先更新 044-B 再同步本節。

### Template Context（對應 NS-RAG-045 SceneTemplate）
- TOON.`template_context` MUST 至少包含：`beats_summary`（依 canonical beat 順序的摘要）、`conflict_features_summary`（來源 044-B rule_evaluations/pattern_features 的 gate/lineage 摘要）、`pattern_features_tags`（CE/Pattern Miner 對齊之受控詞）、`ce_signals_snapshot`（hook/pacing/conflict 高訊號引用）、`source_refs`（傳遞 lineage）。
- Template Builder v2 產出的 SceneTemplate / StoryEngine payload MUST 能無損序列化為上述欄位；禁止在 `template_context` 放入未定義欄位名稱或另起自訂命名。
- 若需擴充 template_context 欄位，必須先提出 Architect Spec Delta（更新 NS-RAG-045 與本節），方可在實作中出現。

### Orchestrator Context（對應 NS-RAG-015）
- TOON.`orchestrator_context` 是 Orchestrator v3 payload 的 canonical 映射，MUST 包含：`selected_template_id`、`branching_options`（候選模板/路徑及其 gating/rationale 摘要）、`ranking_rationale`（分數組成/penalties 摘要，對應 NS-RAG-015 多目標模型）、`evaluator_feedback_trace`（使用的 Scene Evaluator / Pattern Fit signals 摘要）、`intent_signals_used`（tone/tension_curve/pacing_expectation/emotional_arc）。
- Orchestrator v3 僅能在上述欄位下附加決策資訊；新增欄位需先透過 Architect Spec Delta 擴充本節。

## 7. Requirements & Scenarios

### Requirement: TOON-Canonical-Fields-Only
所有下游模組 MUST 僅使用本節列出的 canonical TOON 欄位與枚舉；不得自行創造欄位或值。

#### Scenario: Custom field requires spec delta
- GIVEN Template 模組想新增自訂欄位
- WHEN 該欄位不在 TOON canonical field list 中
- THEN 實作 MUST 改為提出 Architect Spec Delta 更新 TOON，而非直接在程式碼/資料中新增欄位

### Requirement: TOON-Canonical-Beats-Emotion-Conflict
Template Builder v2 / Pattern Miner / Orchestrator v3 MUST 使用 canonical beats taxonomy、emotional_valence 枚舉（rise/fall/rise-fall）、conflict_pattern taxonomy（044-B）進行序列化與判斷。

#### Scenario: Template Builder emits canonical signals
- GIVEN Template Builder v2 正在產出 SceneTemplate
- WHEN 該模板需要情緒與衝突資訊
- THEN 它 MUST 使用 beats ∈ {setup, escalation, midpoint, crisis, payoff}、emotional_valence ∈ {rise, fall, rise-fall}、conflict_pattern.type ∈ 044-B taxonomy，並拒絕未列名的值

### Requirement: TOON-Custom-Fields-Delta-Gate
任何模組若需擴充 TOON 欄位（包含 orchestrator_context/template_context 的新子欄位） MUST 先提交 Architect Spec Delta 並更新本節後才能實作。

#### Scenario: Orchestrator field addition gated
- GIVEN Orchestrator v3 想增加一個新的 orchestrator_context 欄位
- WHEN 尚未在 TOON Spec Canonical Field Mapping 中出現
- THEN PM/Architect MUST 提交 OpenSpec Delta 更新 TOON，再由 Builder 實作，禁止直接在 payload 中添加該欄位

### Requirement: TOON-Serializability
所有 Template Builder / Orchestrator / StoryEngine 產物 MUST 可 losslessly 序列化與反序列化為 TOON schema（含 template_context、orchestrator_context、beats/emotional_valence/conflict_pattern）。

#### Scenario: Payload round-trips to TOON
- GIVEN StoryEngine Payload v3 內含 template_context 與 orchestrator_context
- WHEN 需要持久化或調試
- THEN 該 payload MUST 能 losslessly 映射回完整的 TOON schema，不遺失 canonical 欄位或 lineage

### Requirement: TOON-Naming-Consistency
Pattern / Template / Orchestrator 層級消費或產出的 TOON 欄位 MUST 保持名稱與語意一致，不得重新命名或在各模組間改寫欄位含義。

#### Scenario: Cross-module semantic consistency
- GIVEN Pattern Miner 為場景產生 TOON 片段
- WHEN Template Builder 與 Orchestrator 消費這些 TOON 欄位
- THEN 所有模塊 MUST 使用相同欄位名稱與語意（例如 emotional_valence、conflict_pattern），不可在各自模塊中重新命名或替換語意
