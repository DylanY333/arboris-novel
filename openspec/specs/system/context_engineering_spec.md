# Context Engineering Spec v1

## 1. 目標
- Context Engineering 旨在以高訊號密度的方式壓縮上下文，使 RAG、Template Layer、StoryEngine Payload v2、Evaluator 共享一致且可追蹤的 context 基礎。
- 壓縮策略涵蓋：從檢索結果萃取高階摘要、保留模式化特徵、合併多源資料（角色、世界觀、RAG、CITAF）時維持衝突與節奏訊號。

## 2. 在 RAG / Template Layer 的應用
- RAG Orchestrator 需將 hits 轉換為高階 summary 與 pattern features，並在 Template Layer 中以結構化欄位暴露，供下游模型復用。

## 3. 在 StoryEngine Payload 的應用
- StoryEngine Payload v2 的 `merged_context` 需整合角色卡、世界觀、RAG 摘要與 CITAF 線索，並控制長度上限，優先保留情節張力與角色弧線的關鍵片段。

## 4. 在 Evaluator 模組的應用
- Evaluator（NS-EVAL-001/002/003）需以 Context Engineering 產出的指標（hook、pacing、conflict 等）作為評分依據，確保評估標準與上下文壓縮策略一致。

## 5. 與 OpenSpec / QA 的關係
- 後續 NS-EVAL 系列與 QA 任務撰寫時，需引用本 spec 的 requirement，以確保上下文壓縮與評估指標一體化。

## Cross-Spec Compliance
- 本文件為 `openspec/specs/system/cross_spec_governance_spec.md` 所定義 Unified Upstream Contract 的 CE 構面，提供唯一的 CE canonical 欄位（如 `context bundle`、`merged_context`、`pattern_features`、`hook/pacing/conflict` 信號）。
- 任一下游 spec 在使用 CE 欄位時 MUST 參考 cross_spec_governance_spec.md 中的 canonical references 與命名規則，不得自創別名或變更語意。

## ADDED Requirements
### Requirement: RAG-Orchestrator-CE
RAG Orchestrator MUST convert retrieval hits into high-signal context blocks that include (a) high-level summaries, (b) pattern features such as entities, timelines, and conflicts, and (c) a compact template-ready payload for downstream prompts.

#### Scenario: Hits condensed for templates
- **WHEN** the orchestrator receives a ranked set of retrieval hits
- **THEN** it SHALL emit a context bundle containing summary + pattern features sized to the template budget, preserving conflict/tension cues without exceeding length constraints.

### Requirement: SE-Merged-Context-CE
StoryEngine Payload v2 MUST construct `merged_context` by compressing characters, worldbook, RAG summaries, and CITAF cues into a high-signal block that prioritizes narrative tension, role consistency, and pacing, while respecting payload token budgets.

#### Scenario: Payload assembled from multi-source context
- **WHEN** StoryEngine prepares a generation request
- **THEN** it SHALL assemble `merged_context` from the four sources with explicit ordering (role anchors → world rules → RAG summaries → CITAF cues) and truncate only after high-priority cues are preserved.

### Requirement: EVAL-CE-Score-Basis
Evaluator modules (NS-EVAL-001/002/003) MUST derive hook, pacing, and conflict judgments from Context Engineering outputs, using CE-provided signals as the authoritative basis for scoring narratives.

#### Scenario: Evaluator aligns to CE signals
- **WHEN** an evaluator scores a narrative sample
- **THEN** it SHALL map CE-derived signals (hook moments, pacing beats, conflict checkpoints) to scoring rubrics, rejecting evaluations if CE signals are missing or stale.

### Requirement: QA-CE-Reference
Future NS-EVAL and QA specifications MUST reference this Context Engineering spec to ensure test cases and acceptance criteria are aligned with the CE-produced context format and signals.

#### Scenario: QA spec cross-references CE
- **WHEN** a new QA or EVAL spec is authored
- **THEN** it SHALL cite `openspec/specs/system/context_engineering_spec.md` and incorporate CE signal expectations into scenarios and metrics.
