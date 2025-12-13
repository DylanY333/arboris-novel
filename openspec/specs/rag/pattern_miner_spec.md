# Pattern Miner Specification v1 (NS-RAG-040)

## 1. Purpose
- 定義 Pattern Miner v1 在 Template Layer 中的責任：以 embedding → clustering → metadata extraction 的管線，從小說章節或場景段落萃取可供 CE/TOON/Template Library 消費的模式信號。
- 產出包含粗略 scene_type、beats（粗節奏）、conflict markers 與來源鏈的 pattern payload，為 Template Library（NS-RAG-041）與 Template Layer Glue（NS-RAG-904）提供資料基礎。

## 2. Inputs & Outputs
- Inputs: 已分段的章節/場景文本（含 chapter_id/scene_id/offset）、可選的檢索來源標記、作者或系統提供的 scene intent。
- Outputs: `pattern_payload`，包含 segment/cluster embeddings、cluster labels、rough scene_type、beats（ordered segments with timestamps/offsets）、conflict markers（type/polarity/escalation）、source_refs、quality signals（stage gate flags, metrics）。

## 3. Pipeline Overview
- Stage 1 — Embedding: 以選定的文本 embedding 方法（模型不限，Spec-only）對段落/節點產生向量，保留位置與來源對應。
- Stage 2 — Clustering: 依段落數量與密度自動選擇 k-means / HDBSCAN / rule-based 聚合，產生 cluster labels/centroids 與品質度量。
- Stage 3 — Metadata Extraction: 從 cluster 時序與語義中心提取 beats、衝突/張力標記、粗略 scene_type；組裝 pattern payload 供 CE/TOON/Template Library。

## 4. Stage Gates
- Gate A: embedding_ok — 檢查段落覆蓋率、向量維度/NaN、最大長度約束，失敗時終止。
- Gate B: cluster_ok — 檢查 cluster 數量、最小樣本數、silhouette/離群率，失敗時記錄原因並停止到 Stage 3。
- Gate C: extract_ok — 檢查 beats/scene_type/conflict markers 是否可生成且與 cluster 對齊，失敗時標記 payload 為 unusable，提供 remediation 提示。

## ADDED Requirements
### Requirement: PatternMiner-Embedding-Vectors
Pattern Miner MUST embed章節/場景段落為有序向量序列，保留 segment id、原文 offset、來源標記與 embedding metadata（模型名稱、維度、timestamp），並確保>90% 段落被有效向量覆蓋且無 NaN/零向量。

#### Scenario: Embedding stage produces ordered vectors
- **WHEN** Pattern Miner 接收一章文本並按段落/場景切分
- **THEN** 它 SHALL 以指定 embedding 方法產生有序向量，附帶 segment id/offset/source_refs，覆蓋率≥90%，並輸出 embedding_ok=true 與缺失清單（若有）

### Requirement: PatternMiner-Clustering-Strategy
Pattern Miner MUST 根據段落數量與密度自動選擇 k-means（≥8 段）、HDBSCAN（>30 段或密度不均）、或 rule-based 聚合（≤7 段）；每次 clustering SHALL 輸出 cluster labels、centroids/representatives、quality metrics（silhouette 或離群率）與 cluster_ok 標記。

#### Scenario: Clusters formed with quality metrics
- **WHEN** 一章含 20 個段落進入聚類階段
- **THEN** 系統 SHALL 選用 k-means/HDBSCAN 之一，輸出每段落的 cluster label、centroid 向量與 silhouette/離群率；若品質低於閾值，cluster_ok=false 並附原因

### Requirement: PatternMiner-Metadata-Extraction
Pattern Miner MUST 從 cluster 時序與代表段落中提取 derived metadata：粗略 beats（保持章節順序，至少 3 個節點）、conflict markers（類型：內在/對抗/環境，極性：升溫/緩和/解決，來源段落）、rough scene_type（如 setup/reveal/confrontation/resolution），並對齊至 cluster/segment ids。

#### Scenario: Metadata extracted per cluster
- **WHEN** clustering 成功並產生 cluster_ok=true
- **THEN** Pattern Miner SHALL 為每個 cluster 提供 beats 節點（含順序與引用段落）、至少一個 conflict marker 或明確標記缺失、以及 scene_type 估計；所有欄位附 source_refs 以供 Template Layer 追蹤

### Requirement: PatternMiner-Stage-Gates
Pattern Miner MUST 實施 Gate A/B/C，僅當 embedding_ok=true 才進入 clustering，僅當 cluster_ok=true 才進入 extraction；每次 gate SHALL 記錄狀態、失敗原因、建議 remediation（例如增加段落、調整聚類法），並在 payload 中暴露 extract_ok/cluster_ok/embedding_ok。

#### Scenario: Gate halts on clustering failure
- **WHEN** clustering 產生 silhouette 低於設定閾值或 cluster 數不足
- **THEN** Pattern Miner SHALL 設定 cluster_ok=false、停止 metadata extraction、在 payload 記錄失敗原因與建議（如切換 HDBSCAN 或增大 min_samples）

### Requirement: PatternMiner-TemplateLayer-Exports
Pattern Miner MUST 輸出 `pattern_payload` 供 CE/TOON/Template Library 消費，包含：ordered segment embeddings、cluster labels/centroids、beats/scene_type/conflict markers、source_refs 與 gate 狀態；payload SHALL 可被 Template Layer Glue（NS-RAG-904）引用以維持 end-to-end lineage。

#### Scenario: Payload consumed by Template Layer
- **WHEN** Pattern Miner 完成 extract_ok=true 的 payload
- **THEN** 它 SHALL 輸出符合上列欄位的結構化物件，並能被 CE/TOON 直接讀取（保留 scene_type/beat 順序/pattern features），source_refs 與 gate 狀態可被 Template Library 驗證與追蹤
