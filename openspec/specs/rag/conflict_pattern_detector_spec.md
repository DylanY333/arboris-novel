# Conflict Pattern Detector Specification v1 (NS-RAG-044)

## 1. Purpose
- 定義 Conflict Pattern Detector v1 的責任：在 Pattern Miner 提供的 CHUNK/embedding/cluster 資料上，抽取衝突模式訊號（對抗、內在、權力失衡、威脅→反制），並將結構化結果輸出為 Template Layer 的 pattern_features。
- 與 Pattern Miner（NS-RAG-040）/Scene Beat Extractor（NS-RAG-043）形成「Pattern 三件套」，但不重做分段或聚類，只專注於衝突模式識別與驗證。

## 2. Scope & Boundaries
- Inputs: 章節/場景 CHUNK（含 segment ids/offset/source_refs）、Pattern Miner embeddings/clusters/rough conflict markers、Beat Extractor beats（可選）、CE 高訊號（hook/conflict/pacing）。
- Outputs: conflict_signals（taxonomy、actors、stakes、tension trajectory、power_delta、threat→counteraction arcs）、gate 狀態、source_refs，並轉換為 Template Layer pattern_features。
- Boundaries: (a) 不重新聚類或覆蓋 scene_type，(b) 不直接生成故事內容，(c) 不修改 CE/TOON 結構，只提供可被 CE/Template Layer glue 消費的模式訊號。

## 3. Conflict Taxonomy & Signals
- Controlled taxonomy（至少 5 類，皆需具備 source_refs 與 confidence）：character-vs-character、character-vs-self（內在）、character-vs-environment/force、character-vs-system/institution、power-imbalance（支配/階級/權限）、threat-counteraction chain（威脅→反制→餘波）。
- Signals per instance: actors/roles（可為 self）、stakes（風險/恐懼/目標失敗）、tension gradient（升溫/持平/緩和）、power_delta（優勢方向與幅度）、threat intent + counteraction intent（如逃跑/談判/武力），並標記是否對齊 beats/scene_type。

## 4. Extraction Pipeline（Spec-only）
- Stage 0 — CHUNK ingest: 接收有序 CHUNK + source_refs，檢查長度/覆蓋率與 Pattern Miner gate（embedding_ok/cluster_ok）。
- Stage 1 — Embedding reuse: 優先使用 Pattern Miner embeddings；缺失時補嵌入（標註模型/維度/時間），並輸出 embedding_valid。
- Stage 2 — Signal seeding: 以 lexical cues、dependency/事件線索、CE 高訊號（矛盾/恐懼/觸發）建立候選衝突 span，關聯 segment ids/offset。
- Stage 3 — Taxonomy + power解析: 對候選 span 執行分類（taxonomy 上述集合）、計算 power_delta、威脅→反制鏈，並連結 Pattern Miner clusters/beats（若可）。
- Stage 4 — Validation/gating: 合併重疊訊號、檢查 consistency（actors/stance 是否自洽）、coverage（章節至少一個有效衝突或標記缺失）、confidence，並輸出 gate 標記。
- Stage 5 — Export: 將通過 gate 的 conflict_signals 映射至 Template Layer pattern_features，附 lineage（Pattern Miner ids、CE signal ids、source_refs）與 gate 狀態。

## 5. CE Alignment（矛盾/恐懼/觸發）
- Conflict Detector SHALL 映射：矛盾/對抗 → contradiction markers、恐懼/風險感 → fear-weighted stakes、觸發事件 → trigger anchors（威脅起點）。
- 若 CE 缺失，需標記 mode=degraded 並記錄缺口；若 CE 提供過期/不一致訊號，需在 gating 中標為 inconsistent 並降級信心。

## 6. Gating & Validation
- Gates: embedding_valid（覆蓋率/NaN 檢查）、signal_confident（taxonomy 分類信心+證據 ≥ 阈值）、consistency_ok（actors/stance/power_delta 不矛盾）、coverage_ok（章節至少一條有效衝突或標記缺失原因）、export_ready（pattern_features 成功映射）。
- Failure handling: 若任一 gate=false，需輸出原因與 remediation（例如增加段落、調整閾值或要求 CE 訊號），並標記 payload unusable。

## ADDED Requirements
### Requirement: ConflictDetector-Pipeline-Boundary
Conflict Pattern Detector MUST 執行 CHUNK ingest → embedding reuse → signal seeding → taxonomy/power 解析 → validation → export 的管線，並遵守邊界：不得重新聚類或改寫 Pattern Miner 的 scene_type/cluster 結果，只在其 artifacts 上生成衝突訊號。

#### Scenario: Pipeline runs without reclustering
- **WHEN** Detector 接收 Pattern Miner 的 CHUNK + embeddings + cluster labels
- **THEN** 它 SHALL 驗證 embedding 覆蓋、進行候選衝突檢測與 taxonomy 標註、計算 power_delta/threat→counteraction，並在 validation 後輸出 conflict_signals；全程不重新聚類或覆寫 scene_type

### Requirement: ConflictDetector-Taxonomy-Signals
Detector MUST 使用受控 taxonomy {character-vs-character, character-vs-self, character-vs-environment/force, character-vs-system/institution, power-imbalance, threat-counteraction} 標註衝突實例，並為每個實例記錄 actors/roles、stakes、tension gradient、power_delta、threat intent/counteraction、source_refs 與 confidence。

#### Scenario: Signals captured with taxonomy and power
- **WHEN** 章節存在角色對抗與威脅→反制的橋段
- **THEN** Detector SHALL 標註至少一條 character-vs-character 衝突，計算 power_delta（誰佔優勢）、記錄威脅與反制 intent，並保留 source_refs/offsets 與 confidence

### Requirement: ConflictDetector-CE-Alignment
Detector MUST 將衝突訊號映射至 CE 的矛盾/恐懼/觸發欄位：對抗/內在衝突 → contradiction，風險/恐懼 → fear-weighted stakes，威脅起點 → trigger anchors；CE 訊號缺失時需標記 mode=degraded 並記錄缺口。

#### Scenario: CE mapping with degraded fallback
- **WHEN** CE 提供矛盾與觸發訊號但缺少恐懼權重
- **THEN** Detector SHALL 將分類出的衝突對應到 CE contradiction/trigger，對恐懼權重標記缺失並將模式設為 degraded，同時保留映射關係與 confidence

### Requirement: ConflictDetector-Gating-Validation
Detector MUST 執行 gating：embedding_valid、signal_confident、consistency_ok、coverage_ok、export_ready；任一 gate=false 時，需阻止不可信輸出並提供 remediation（如需要更多段落、調降分類閾值或要求 CE 更新）。

#### Scenario: Gate blocks inconsistent signals
- **WHEN** 內在衝突與外在對抗在 actors/stance 上互斥或 evidence 達不到閾值
- **THEN** Detector SHALL 設定 consistency_ok=false、停止 export_ready，並在 payload 記錄失敗原因與 remediation（例如重新審查 actors 標註或加強 CE cue）

### Requirement: ConflictDetector-TemplateLayer-Export
Detector MUST 將通過 gate 的 conflict_signals 轉換為 Template Layer 的 pattern_features，包含 taxonomy label、actors、stakes/fear_weight、tension gradient、power_delta、threat→counteraction chain id、CE/Pattern Miner source_refs、gate 狀態；payload SHALL 可被 Template Layer Glue 直接引用。

#### Scenario: Exports pattern_features with lineage
- **WHEN** 衝突訊號通過所有 gates
- **THEN** Detector SHALL 輸出 pattern_features 陣列，內含 taxonomy + power_delta + threat/counteraction 序列、CE mapping 與 source_refs，並保留 gate 狀態供 Template Layer Glue/Template Library 驗證
