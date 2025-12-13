# Scene Beat Extractor Specification v1 (NS-RAG-043)

## 1. Purpose
- 定義 Scene Beat Extractor 的責任：在 Pattern Miner 向量與 CE 高訊號的基礎上，抽取 setup/escalation/midpoint/crisis/payoff 的敘事節拍，並輸出 TOON 相容的 beats（midpoint-turn、crisis-drop、payoff/resolution 僅作為語意別名，不作為欄位值）。
- 作為 Template Builder v2（NS-RAG-045）前置的 spec，確保 Template Layer Glue（NS-RAG-904）可直接對齊 lineage 與節奏訊號。

## 2. Scope & Boundaries
- Inputs: 已切分的章節/場景 CHUNK（含 segment ids/offset/source_refs）、Pattern Miner embeddings/clusters 與 scene_type、CE high-signal summaries/pattern_features（hook、pacing、conflict）、可選評估提示。
- Outputs: 有序 beats[]（taxonomy: setup/escalation/midpoint/crisis/payoff；欄位值使用 canonical lowercase），附 offsets、source_refs、confidence、CE/Pattern Miner 對應與 gate 狀態，格式直接對應 TOON。
- Boundary: Pattern Miner 負責初始分段/embedding/聚類與粗 scene_type；Scene Beat Extractor 只在其 artifacts 上產出節拍標註，不重做聚類或改寫 scene_type。
- Out of scope: 修改 Template Library schema、評分演算法或 StoryEngine 生成策略。

## 3. Pipeline（Spec-only）
- Stage 0 — CHUNK ingest: 接收有序 CHUNK，保留 segment id/offset/source_refs，檢查覆蓋率與最小/最大長度。
- Stage 1 — Embedding reuse/validation: 優先使用 Pattern Miner embeddings；缺失時才產生 embedding（註明模型/維度/timestamp）。檢查 coverage、NaN、零向量。
- Stage 2 — Signal assembly: 整合 (a) embedding 鄰接/cluster 時序，(b) CE high-signal cues（hook/conflict/pacing）、pattern_features，(c) 文本/結構特徵（對話比例、段落斷點）。
- Stage 3 — Beat detection: 先套用 rule-based heuristics（位置 priors、張力/衝突梯度、CE markers），可選 ML 序列標註器；若 ML confidence < 閾值，回退規則結果並記錄原因。
- Stage 4 — Alignment/export: 生成 TOON `beats[]`（含 taxonomy、intent/outcome 或摘要）、emotional_valence hints（若可推）、pattern_features refs、source_refs 與 gate/模式標記。

## 4. Beat Taxonomy
- setup — 起手鋪陳，建立 premise/目標/風險，對應 CE hook/context anchors。
- escalation — 張力上升或複雜化，衝突加劇。
- midpoint — 樞紐或反轉（turn/twist），改變策略或認知。
- crisis — 低谷或重大挫敗，為 payoff 做準備（含節奏 drop）。
- payoff — 衝突支付或收束，穩定情緒或交付結果（亦作 resolution）。

## 5. Alignments
- CE alignment: CE 高訊號（hook、pacing、conflict checkpoints）為優先證據，缺失時進入 degraded 模式並標記原因。
- TOON alignment: 輸出直接填入 TOON `beats[]`，保留情緒走勢提示與 pattern_features lineage 以供 Template Layer Glue 校驗。

## 6. Beat Data Model & Naming Consistency (Delta v1)
- Authoritative `beat_type` values（全域受控詞，string lowercase）：`["setup", "escalation", "midpoint", "crisis", "payoff"]`。任何 slash/alias（midpoint-turn、crisis-drop、payoff/resolution）僅為說明性語意，欄位值一律使用 canonical 字串。
- Beat record shape（payload_v3 / pattern_payload 相容）：`{ beat_type: str, start_segment_index: int, end_segment_index: int, notes?: str }`
  - `start_segment_index` / `end_segment_index`：0-based、含頭含尾，`end_segment_index >= start_segment_index`，對應來源 CHUNK segment 順序。
  - `notes`：可省略或為空字串，用於簡述 intent/outcome/情緒提示；不得存放結構化欄位的替代資訊。
- Naming & schema consistency：所有 Pattern Layer / Template Layer / Orchestrator / Evaluator 若消費 beats，MUST 使用上述 canonical `beat_type` 值與欄位名稱，不得混用大小寫或別名，也不得依賴未定義欄位。

## ADDED Requirements
### Requirement: SceneBeatExtractor-Pipeline
Scene Beat Extractor MUST 執行 CHUNK ingest → embedding reuse/validation → signal assembly → beat detection（規則 + 可選 ML）→ TOON 導出的管線，並為每階段記錄 gate 狀態。

#### Scenario: Pipeline runs with fallback
- **WHEN** 章節 CHUNK 與 Pattern Miner embeddings 被提供
- **THEN** extractor SHALL 驗證 embeddings、組合 CE + 結構信號、執行規則式節拍偵測並可啟用 ML 標註；若 ML 信心 < 閾值則回退規則，並輸出 TOON beats 搭配 gate metadata

### Requirement: SceneBeatExtractor-Taxonomy
Extractor MUST 以受控 taxonomy {setup, escalation, midpoint, crisis, payoff} 標註所有節拍，保持順序與 offsets 對齊來源 CHUNK；不得輸出其他大小寫或別名。

#### Scenario: Beats typed with offsets
- **WHEN** 對某場景輸出節拍
- **THEN** 每個 beat SHALL 具一 taxonomy label（限於上述集合）、含來源 segment ids/offsets、維持時間順序，供 TOON 消費

### Requirement: SceneBeatExtractor-PatternMiner-Boundary
Extractor MUST 消費 Pattern Miner 的 embeddings/clusters/scene_type/source_refs 作為權威輸入，禁止重新聚類或改寫 scene_type；僅在其上推導節拍與序列。

#### Scenario: Uses Miner artifacts without reclustering
- **WHEN** Pattern Miner payload 提供 cluster 時序與 embeddings
- **THEN** extractor SHALL 直接用這些向量定位節拍，避免重新聚類，保持 scene_type 不變，並把 source_refs 傳遞到輸出 beats

### Requirement: SceneBeatExtractor-CE-Alignment
Extractor MUST 將 CE high-signal cues（hook/conflict/pacing）作為加權證據參與節拍判定，且在缺失/過期時標示 degraded 模式與缺口。

#### Scenario: CE-guided detection
- **WHEN** CE 為章節提供 hook/conflict/pacing 訊號
- **THEN** extractor SHALL 使用這些訊號決定 setup/escalation/midpoint/crisis/payoff 的位置，於每個 beat 註明所引用的 CE signal ids，並在 CE 缺失時標記 mode=degraded

### Requirement: SceneBeatExtractor-TOON-Export
Extractor MUST 輸出 TOON 相容的 `beats[]`，含 taxonomy、intent/outcome 摘要、可用時的 emotional_valence 提示、pattern_features 對應與 source_refs，以供 Template Layer Glue 與 Template Builder v2 直接攝取。

#### Scenario: Exports TOON beats with lineage
- **WHEN** 節拍偵測完成且 gates 有效
- **THEN** extractor SHALL 輸出 TOON `beats[]`，每個節點包含 taxonomy、簡述 intent/outcome、引用 CE/Pattern Miner 證據、可用的情緒提示與 gate 狀態，讓 Template Builder 可驗證 lineage

### Requirement: SceneBeatExtractor-Quality-Gates
Extractor MUST 提供 embedding_valid、signal_sufficient、beat_confident 等 gate 標記；若信心不足則附 remediation 提示（如要求更長 CHUNK 或調整閾值），並可標記 payload unusable。

#### Scenario: Gate blocks low-confidence beats
- **WHEN** embedding 覆蓋率 <90% 或節拍信心低於設定值
- **THEN** extractor SHALL 將對應 gate 設為 false，停止或標註 TOON 輸出為不可用，並提供 remediation 提示以便重跑

### Requirement: SceneBeatExtractor-Naming-Consistency
Scene Beat Extractor MUST 將 `beat_type` 限定為 canonical 集合 {setup, escalation, midpoint, crisis, payoff}，並要求所有消費者遵循相同字串，不接受大小寫/別名混用；遇到未知值時 MUST fail-closed 或回報 gate false。

#### Scenario: Rejects unknown beat_type
- **WHEN** 模組（Template Builder v2 / Orchestrator / Evaluator）讀取 `beat_type` 並發現值不在 {setup, escalation, midpoint, crisis, payoff}
- **THEN** 該模組 SHALL 將輸入標記為無效或 degraded，停止使用該 beats 列表並回報 remediation，而非默默降級為其他名稱

### Requirement: SceneBeatExtractor-Beat-Shape-Consistency
Extractor MUST 對每個 beat 輸出固定欄位 `{beat_type, start_segment_index, end_segment_index, notes?}`，使用 0-based 含頭含尾 segment index，`end_segment_index >= start_segment_index`，`notes` 可為空/省略；下游不得依賴未定義欄位。

#### Scenario: Downstream consumes fixed shape
- **WHEN** Pattern Miner、Template Builder v2 或其他模組消費 beats
- **THEN** 它們 SHALL 能以固定欄位讀取（不得依賴隱含欄位），並假設索引為 0-based、含頭含尾；若缺失或順序錯誤須視為 degraded
