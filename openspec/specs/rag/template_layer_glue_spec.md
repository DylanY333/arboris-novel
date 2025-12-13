# Template Layer Glue Specification v1

## 1. Purpose
- 定義 Pattern Miner → CE → TOON → Template Library 的模板生成管線，確保模式萃取、上下文壓縮、結構化轉換與模板產出之間的資料與信號可追溯且一致。
- 作為 Template Builder v2（NS-RAG-045）與 Template Ranking（NS-RAG-046）的骨架依據，沿用 Template Library v1（NS-RAG-041）的欄位與約束。

## 2. Pipeline Overview
- Stage 1 — Pattern Miner（NS-RAG-040/043/044）：輸出衝突/場景節拍/模式標記與來源引用。
- Stage 2 — Context Engineering（NS-SYS-901）：將 Miner 輸出壓縮為 pattern_features、高階摘要與可映射到 TOON 的結構訊號。
- Stage 3 — TOON（NS-SYS-902）：生成 beats/emotional_valence/structure 並對齊 CE pattern_features，形成模板的結構化骨架。
- Stage 4 — Template Builder（NS-RAG-041/045）：將 TOON + CE metadata 正規化為 Template Library 紀錄，填入 quality_score 並提供查詢/排序欄位。

## ADDED Requirements
### Requirement: Template-Pipeline-Traceability
Template Layer MUST preserve end-to-end lineage from Pattern Miner → CE → TOON → Template Library, retaining source_refs and pattern_features mapping across all stages.

#### Scenario: Pattern mining output becomes traceable template record
- **WHEN** NS-RAG-040/043/044 產生場景節拍與衝突模式
- **THEN** CE SHALL map them into pattern_features with source_refs, TOON SHALL embed those features into beats/emotional_valence, and Template Builder SHALL persist the lineage fields unchanged into Template Library

### Requirement: Template-CE-TOON-Consistency
Template Builder MUST enforce consistency between CE pattern_features and TOON outputs: every beat and emotional_valence segment SHALL map to CE-derived features, and schema validation SHALL reject mismatches or missing alignments.

#### Scenario: TOON alignment checked against CE features
- **WHEN** TOON 提供 beats/emotional_valence/structure 與 CE 提供 pattern_features
- **THEN** Template Builder SHALL validate that beats carry referenced pattern_features, emotional_valence aligns with CE tension signals, and any orphaned features or schema gaps cause the template to be rejected

### Requirement: Template-Pipeline-Validation-Gates
The pipeline MUST provide validation gates per stage: (a) Miner payload completeness, (b) CE schema + controlled vocabulary mapping, (c) TOON schema conformance, (d) Template Library schema (scene_type, beats[], emotional_valence, pattern_features[], source_refs[], quality_score) as per NS-RAG-041.

#### Scenario: Stage gate blocks invalid payload
- **WHEN** 任一階段輸入缺失必填欄位或違反受控詞彙/TOON schema
- **THEN** 該階段 SHALL fail fast with a reasoned error, preventing downstream Template Library ingestion and marking the candidate for remediation

### Requirement: Template-Quality-Score-Sourcing
`quality_score` in Template Library MUST originate from Evaluator outputs (e.g., NS-EVAL-001 Scene Evaluator or its successors), and the pipeline SHALL record evaluator_context references alongside the score.

#### Scenario: Evaluator populates template quality
- **WHEN** Evaluator 完成對模板候選的評估
- **THEN** Template Builder SHALL ingest the evaluator’s score/rationale, set quality_score accordingly (or pending if unavailable), and store evaluator_context/source_refs for reranking and audits

### Requirement: Template-Builder-Outputs
Template Builder v2 MUST emit Template Library-ready records with normalized scene_type, ordered beats, emotional_valence curves, CE-aligned pattern_features, source_refs lineage, and quality_score, ensuring compatibility with NS-RAG-041 retrieval interfaces.

#### Scenario: Builder writes library-compatible template
- **WHEN** Builder 組裝完成 TOON + CE metadata
- **THEN** 它 SHALL output a record that passes Template Library schema validation, keeps beats/emotional_valence ordering, maps pattern_features to CE vocabulary, and exposes quality_score for downstream selection/rerank
