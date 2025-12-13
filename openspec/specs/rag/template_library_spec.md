# Template Library Specification v1

## 1. 目標
- 將 Template Library 定義為正式模組，提供可被 RAG Orchestrator v2 與 StoryEngine Payload v3 直接消費的結構化模板資料。
- 以 TOON 與 Context Engineering（CE）產出的 metadata 作為模板的核心 schema，確保來源可追蹤、品質可評估、查詢可依敘事功能分類。

## 2. Template Library Schema
- `template_id`: 全域唯一識別碼（可由存儲層生成或由 Template Builder 指定）。
- `scene_type`: 敘事功能分類（如 setup/reveal/confrontation），供 Orchestrator v2 以場景職責查詢。
- `beats[]`: 來源為 TOON 的節拍序列，保留 intent/outcome 或 narrative label，維持順序。
- `emotional_valence`: 情緒走勢或區間，可對應 TOON 曲線。
- `pattern_features[]`: CE/Pattern Mining 萃取的模式化標記（伏筆、反轉、瓶頸、節奏點等）。
- `source_refs[]`: 來源素材或典範的引用（例：Pattern Mining 標註的作品/章節/段落）。
- `quality_score`: Evaluator 預留欄位，記錄模板品質分數或狀態（例如 pending/approved）。

## 3. Metadata 來源鏈
- Pattern Mining → CE → TOON → Template：Pattern Mining 萃取原始敘事模式，CE 生成 pattern_features 與摘要，TOON 將其結構化為 beats/emotional_valence，最終 Template Library 以 schema 儲存，附帶 source_refs 與 quality_score。

## 4. Ingestion Pipeline（Spec-only）
- 接收來源：Pattern Miner 產出的候選模板、CE 壓縮的 pattern features、TOON 轉出的 beats/emotional_valence。
- 驗證：校驗 schema 必填欄位（template_id/scene_type/beats/emotional_valence/pattern_features/source_refs），並檢查 beats 順序與情緒軸完整性。
- 正規化：對 scene_type 使用受控詞彙；pattern_features 需映射至 CE 定義集合；source_refs 需標註來源型別與定位資訊。
- 品質標記：若 Evaluator 分數可用，填入 quality_score；否則標記為 pending，允許後續更新。
- 儲存與索引：Template Library 必須建立以 `scene_type` 與 `pattern_features` 為主索引的查詢介面，並保留 template_context 供 StoryEngine 注入。

## 5. RAG Integration Points
- Orchestrator v2 MUST 以 `scene_type` 作為主要查詢鍵取得模板，並可選用 `pattern_features` 作為過濾或 rerank 條件。

## 6. StoryEngine Integration
- StoryEngine Payload v3 MUST 能將取得的模板注入 `template_context`，包含 beats、emotional_valence、pattern_features 以及 source_refs，供生成與評估流程使用。

## ADDED Requirements
### Requirement: Template-Library-Schema-Completeness
Template Library MUST persist每個模板為結構化紀錄，至少包含 `template_id`, `scene_type`, `beats[]`, `emotional_valence`, `pattern_features[]`, `source_refs[]`, `quality_score`，其中 beats 與 emotional_valence 需符合 TOON，pattern_features 需可追溯至 CE/Pattern Mining。

#### Scenario: Template saved with TOON and CE metadata
- **WHEN** 一個新的模板由 Pattern Miner/CE 輸入 Template Library
- **THEN** 系統 SHALL 驗證並保存上述全部欄位，確保 beats/emotional_valence 來自 TOON 並保留順序，pattern_features 與 source_refs 保留來源鏈，quality_score 可預設 pending

### Requirement: Template-Ingestion-Pipeline
Template Library MUST 提供無程式碼的 ingestion pipeline 規範，涵蓋來源接收、schema 驗證、正規化（scene_type/feature 集合）、品質標記與索引建立，並拒絕缺失核心欄位的模板。

#### Scenario: Ingestion validates and indexes templates
- **WHEN** 管道接收來自 Pattern Miner/CE/TOON 的模板 payload
- **THEN** 它 SHALL 驗證必填欄位，映射 scene_type 至受控詞彙，規範 pattern_features 與 source_refs，填入或保留 quality_score，並將模板索引於 scene_type 與 pattern_features 以供查詢

### Requirement: Template-RAG-Orchestrator-Query
Orchestrator v2 MUST 能以 `scene_type` 查詢 Template Library，並取得對應模板的 template_context（beats/emotional_valence/pattern_features/source_refs/quality_score），以支持 RAG 運行時選型與 rerank。

#### Scenario: Orchestrator queries templates by scene type
- **WHEN** Orchestrator v2 需要為某場景生成或補全內容
- **THEN** 它 SHALL 以 scene_type 為主鍵檢索模板，並可附加 pattern_features 過濾；回傳值包含完整 template_context，且品質欄位可供選擇最佳模板

### Requirement: Template-StoryEngine-Payload
StoryEngine Payload v3 MUST 能注入 `template_context`，將模板的 beats/emotional_valence/pattern_features/source_refs 與 quality_score 合併到生成請求，並保持與 RAG/Template Library 來源的可追蹤性。

#### Scenario: StoryEngine injects template_context
- **WHEN** StoryEngine 準備生成請求
- **THEN** 它 SHALL 從 Template Library 載入 template_context 並注入 Payload v3，保留 beats 順序、情緒走勢、pattern_features 與來源引用，並在評估或裁剪時遵守 quality_score/狀態
