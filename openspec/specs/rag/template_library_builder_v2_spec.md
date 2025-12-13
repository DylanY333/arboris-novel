# Template Library Builder v2 Specification (NS-RAG-045)

## 1. Purpose
- 定義 Template Library Builder v2 的端到端整合：消費 Pattern Miner（NS-RAG-040）、Scene Beat Extractor（NS-RAG-043）、Conflict Pattern Detector + Ruleset（NS-RAG-044/044-B）與 CE（NS-SYS-901），組裝 TOON 結構並輸出 Template Library 兼容的模板紀錄。
- 作為 Template Layer Glue（NS-RAG-904）與 Conflict → Template Ranking（NS-RAG-046）的前置設計，提供實作級資料契約、驗證閘與 lineage 規範；本 spec 僅涵蓋設計，不含程式碼。

## 2. Scope & Boundaries
- In-scope: Pipeline 編排（Pattern Miner → Beat Extractor → Conflict Detector/Ruleset → CE uplift → TOON struct → Template assembly）、ID/normalization 策略、metadata schema、初始排序輸出（對應 NS-RAG-046）。
- Out of scope: StoryEngine 模組改動（依 NS-WF-003 限制）、具體模型/演算法實作、Template Ranking 完整 API（以 NS-RAG-046 為準）。

## 3. Pipeline Overview (Spec-only)
1) Input ingest: 接收 Pattern Miner pattern_payload（embedding_ok/cluster_ok/extract_ok gates）、scene_type/cluster/beat hints、source_refs。
2) Beat uplift: 透過 Scene Beat Extractor（NS-RAG-043）將章節 CHUNK → taxonomy 化 beats，驗證 embedding_valid/signal_sufficient gates。
3) Conflict enrichment: 以 Conflict Detector + Ruleset（NS-RAG-044/044-B）生成 conflict_signals/pattern_features，計算 normalized_score 與 gate_state。
4) CE alignment: 將 beats + conflict_signals 映射為 CE pattern_features/high-signal summaries（hook/pacing/conflict），標記 degraded/gate 狀態。
5) TOON assembly: 產出 TOON `beats[]`、`emotional_valence` hints、pattern_features 對齊、scene_type normalization。
6) Template assembly: 建立模板紀錄（schema 見 §5），分配 template_id，計算初始 quality/ranking placeholders，寫入 lineage/gates。
7) Ranking handoff: 將模板紀錄轉換為 Ranking input（NS-RAG-046 component scores、conflict_trace、applied_penalties），供後續排序。

## 4. Template ID & Normalization Rules
- template_id 選擇：優先使用來源作品+scene signature（scene_type + hash(cluster ids + offsets)），若衝突則附加 dedup salt；禁止覆蓋既有 template_id。
- scene_type normalization：受控詞彙 {setup, reveal, confrontation, escalation, resolution, twist}，若 Miner 粗 label 不在集合，映射為最接近功能並標記 normalized_from。
- beats normalization：taxonomy 需符合 NS-RAG-043 canonical（setup/escalation/midpoint/crisis/payoff；欄位值用 lowercase 無別名）；缺失時用 degraded flag 並不可上架。
- pattern_features normalization：映射至 CE vocabulary，若 Ruleset 提供 intent-tuned profile，需記錄 weight_profile/ruleset_version。

## 5. Template Metadata Schema (Builder v2 Output)
- `template_id`, `scene_type`, `beats[]`（TOON taxonomy + intent/outcome + offsets + source_refs + gate lineage）、`emotional_valence`（points or segments aligned to beats）、`pattern_features[]`（含 conflict_signals ids、CE mapping、ruleset_version/weight_profile）、`source_refs[]`、`quality_score`（可為 pending）、`gates`（miner/beat/conflict/ce/toon/template）、`lineage`（component ids + timestamps + normalized_from）、`ranking_trace`（conflict_score/components from NS-RAG-046）、`metadata`（profile flags, evaluator_context ref placeholder, `partial_beats` flag）。

## 6. Beats Requirements & Degradation Rules (Delta v1)
- Beats completeness flag：
  - partial_beats MUST be stored at `template.metadata.partial_beats` (bool); no alternative paths are allowed.
  - Semantics：true 表示模板生成時 beats 不完整/缺失（degraded 模式）；false 表示 beats 完整且符合 canonical（normal 模式）。
- Normal/full beats mode：
  - GIVEN pattern_payload 含完整 beats，且 `beat_type` 均屬 NS-RAG-043 canonical 集合 {setup, escalation, midpoint, crisis, payoff}
  - THEN Builder v2 MUST 直接使用該 beats 填入 SceneTemplate `beats[]`，不省略、不改名，並標記 metadata.partial_beats=false。
- Degraded/partial beats mode：
  - GIVEN pattern_payload 缺少 beats 或 beats 不完整/不在 canonical 集合
  - THEN Builder v2 MUST 仍產生可用 Template（不得 silent fail），標記 metadata.partial_beats=true，且不得偽造完整 beats 列表；其他欄位（pattern_features/conflict_features/lineage）仍需依既有規則輸出。
- Downstream guidance：
  - Pattern Miner / Orchestrator / Evaluator 消費模板時，MUST 檢查 metadata.partial_beats 標記以決定是否啟用基於 beats 的策略；不得假設 beats 一定存在，需具備 degraded 容錯並可改用 pattern_features/conflict_signals。

## 7. Emotional Valence Model
- 值域：受控集合 {rise, fall, rise-fall, flat, unknown}，其中 `unknown` 僅作為 degraded fallback。
- 計算基礎：依 TOON beats 的情緒張力梯度（setup→escalation/midpoint→crisis/drop→payoff/resolution）的強弱與轉折，必要時對齊 CE tension/conflict signals；不得憑空猜測未觀測到的情緒弧線。
- 對齊規則：`emotional_valence` 需與 beats 對齊（全段或分段皆可），rise/fall/rise-fall 由 beats 的張力走勢決定，flat 代表低變化張力且無明顯峰值。
- Degraded 處理：若 beats 缺失、offset 無法排序、或 CE/conflict signals 不足以判定弧線，`emotional_valence` MUST 設為 `unknown` 並標記 degraded/gate 理由；不得輸出推測值。

## 8. Deterministic template_id Construction
- template_id 定義：template_id = hash(canonical(scene_type) + canonical(cluster_signature) + canonical(beats) + canonical(conflict_signals) + canonical(pattern_features))；同一 canonical 輸入 MUST 產生相同 template_id。
- canonicalization：scene_type 使用受控詞彙與 normalized_from；cluster_signature 由來源作品 id + cluster id + offsets 正規化；beats 依 start_offset 升序與 TOON taxonomy/intent/outcome 序列化（忽略純描述文字差異）；conflict_signals、pattern_features 以 stable id/slug 升序，移除非語意欄位（如格式化或順序隨機的輔助欄位）；未排序集合須排序後再 hash。
- Salt/碰撞：若 hash 與現有 template_id 衝突，附加 deterministic salt（e.g., `-1`, `-2` 序列化）而不覆寫既有模板；salt 也包含於 canonical 表示以確保可重放。
- 與 NS-RAG-047 關聯：template_id 表示模板身份；版本欄位與生命周期管理由 NS-RAG-047 管理，此處不新增/變更版本欄位。

## ADDED Requirements
### Requirement: BuilderV2-Beats-Full-Mode
Template Builder v2 MUST 在 pattern_payload 提供完整 beats（符合 NS-RAG-043 canonical {setup, escalation, midpoint, crisis, payoff}）時，將 beats 原樣填入 SceneTemplate，保持欄位/命名不變，並標記 metadata.partial_beats=false。

#### Scenario: Full beats preserved
- **WHEN** pattern_payload 含完整 beats 且所有 `beat_type` 屬於 canonical 集合
- **THEN** Builder SHALL 將 beats[] 原樣寫入模板（不刪減、不改名），並於輸出中標記 metadata.partial_beats=false，同時維持其他 schema 欄位正常輸出

### Requirement: BuilderV2-Beats-Degraded-Mode
Template Builder v2 MUST 在缺少 beats 或 `beat_type` 不屬 canonical 集合時採用 degraded 模式：仍生成 Template、標記 metadata.partial_beats=true、不得偽造/猜測 beats 列表，並確保 pattern_features/conflict_features/lineage/gates 依既有規則完整輸出。

#### Scenario: Partial beats flagged without fabrication
- **WHEN** pattern_payload 缺少 beats 或只含不完整/非 canonical `beat_type` 的 beats
- **THEN** Builder SHALL 仍產出模板並標記 metadata.partial_beats=true，保留既有欄位（pattern_features/conflict_features/lineage），且不得生成虛構的 beats 以填補缺口

### Requirement: BuilderV2-Downstream-Partial-Beats-Usage
Downstream Orchestrator/Evaluator MUST 依據 metadata.partial_beats 標記處理模板：metadata.partial_beats=true 時，不得假設 beats 完整存在，需改用其他特徵（pattern_features/conflict_signals）或降級策略；metadata.partial_beats=false 時可啟用完整 beats 依賴。

#### Scenario: Degrade strategies based on partial flag
- **WHEN** Orchestrator 讀取一個 metadata.partial_beats=true 的 SceneTemplate
- **THEN** Orchestrator/Evaluator SHALL 避免套用必須完整 beats 的策略，轉而依據 pattern_features/conflict_signals 或替代特徵執行，並記錄降級決策於 lineage/logging

### Requirement: BuilderV2-Pipeline-Integration
Template Library Builder v2 MUST orchestrate Pattern Miner → Scene Beat Extractor → Conflict Detector + Ruleset → CE uplift → TOON assembly → Template assembly, honoring upstream gate states and halting export when any required gate is false or degraded without remediation.

#### Scenario: Pipeline halts on failed gates
- **WHEN** Pattern Miner 標記 cluster_ok=true 但 Beat Extractor 的 signal_sufficient=false
- **THEN** Builder SHALL stop before TOON assembly, propagate the failed gate/reason into lineage, and mark the candidate template as unusable without emitting ranking input

### Requirement: BuilderV2-TemplateId-Normalization
Builder v2 MUST assign template_id via scene signature (scene_type + cluster/offset hash) with collision-safe salt, normalize scene_type/beats/pattern_features to controlled vocabularies, and record `normalized_from` when Miner labels deviate.

#### Scenario: Scene type normalized with lineage
- **WHEN** Miner 提供 scene_type=`showdown`（非受控詞）
- **THEN** Builder SHALL map it to `confrontation`, note `normalized_from=showdown`, keep the signature-based template_id, and include the mapping in lineage for audit

### Requirement: BuilderV2-Metadata-Schema
Builder v2 MUST emit templates matching the schema in §5: `template_id`, normalized `scene_type`, TOON-aligned `beats[]`（with intent/outcome/offsets/source_refs/gates）、`emotional_valence` aligned to beats, CE-mapped `pattern_features[]`（含 ruleset_version/weight_profile/conflict_signal_ids）、`source_refs[]`, `quality_score` (or pending), `gates`, `lineage`, `ranking_trace` placeholders.

#### Scenario: Schema enforcement with pending quality
- **WHEN** Builder 組裝一個無 Evaluator 分數的模板
- **THEN** it SHALL set quality_score=pending, still require all other schema fields populated/normalized, and reject the template if beats or pattern_features are missing or unaligned to TOON taxonomy

### Requirement: BuilderV2-Conflict-Ranking-Integration
Builder v2 MUST transform conflict_signals/rule_evaluations into Ranking inputs per NS-RAG-046: compute conflict_score using gate-weighted normalized_score, attach weight_profile/ruleset_version, apply penalties (low_conflict, missing_threat_chain, power_misalignment, coverage_gap), and expose `ranking_trace` for downstream Template Ranking.

#### Scenario: Ranking trace with penalties
- **WHEN** a template has threat-counteraction=weak, cumulative_flag=false, and scene_type=confrontation
- **THEN** Builder SHALL compute conflict_score using weak gate weight, apply low_conflict and missing_threat_chain penalties, and write ranking_trace {conflict_score, applied_penalties[], weight_profile_id, ruleset_version, conflict_trace ids} into the template record

### Requirement: BuilderV2-CE-TOON-Alignment
Builder v2 MUST align CE pattern_features/high-signal summaries to TOON beats/emotional_valence: each beat references CE signal ids and conflict_signals (if present), emotional_valence follows CE tension gradient, and any orphaned CE features MUST block export with remediation noted.

#### Scenario: CE orphan blocks export
- **WHEN** CE outputs a pacing hook not referenced by any TOON beat
- **THEN** Builder SHALL set the template gate to false, record the orphaned CE signal id in lineage, and require remediation before the template can be emitted

### Requirement: BuilderV2-Lineage-Traceability
Builder v2 MUST preserve end-to-end lineage fields: miner_ids/beat_ids/conflict_signal_ids/ruleset_version/weight_profile/ce_signal_ids/toon_beats/template_id, gate states, normalized_from mappings, timestamps, and source_refs, ensuring rerun/replay and auditability.

#### Scenario: Lineage persisted across components
- **WHEN** a template is assembled from Pattern Miner cluster c7, Beat Extractor beat_id b3, Ruleset version v1.2 intent-tuned profile
- **THEN** Builder SHALL store these ids with timestamps and gate states in lineage, along with normalized_from (if applied) and source_refs, enabling Template Layer Glue and Ranking to replay the assembly

### Requirement: Emotional-Valence-From-Beats
Builder v2 MUST derive emotional_valence from TOON-aligned beats/CE signals using the controlled set {rise, fall, rise-fall, flat, unknown}, selecting the curve that matches observed emotional tension.

#### Scenario: Beats indicate rise-fall arc
- **GIVEN** a pattern_payload whose beats show setup → escalation → midpoint-turn → crisis → payoff with a clear peak then release
- **WHEN** Template Builder v2 computes emotional_valence
- **THEN** emotional_valence MUST be `rise-fall` (not guessed differently) and aligned to the beats

### Requirement: Emotional-Valence-Degraded-Mode
Builder v2 MUST fall back to the degraded value `unknown` when beats or CE/conflict signals are insufficient to determine an emotional arc, and record the degraded reason.

#### Scenario: Missing beats triggers unknown
- **GIVEN** a pattern_payload with missing beats/offsets and sparse CE/conflict signals
- **WHEN** Template Builder v2 computes emotional_valence
- **THEN** emotional_valence MUST be set to `unknown` with degraded/gate rationale, avoiding any inferred guess

### Requirement: Template-Id-Determinism-Same-Input
Builder v2 MUST produce identical template_id values for identical canonicalized inputs (pattern_payload + knowledge_entries) across repeated runs.

#### Scenario: Stable template_id on rerun
- **GIVEN** a fixed pattern_payload and associated knowledge_entries with no semantic changes
- **WHEN** Template Builder v2 normalizes and generates template_id twice
- **THEN** template_id MUST be identical across both runs with no salt changes

### Requirement: Template-Id-Canonicalization
Builder v2 MUST canonicalize ordering-insensitive fields before hashing so non-semantic permutations do not alter template_id.

#### Scenario: Unordered inputs yield same id
- **GIVEN** two pattern_payload objects that differ only by beat list ordering (sortable by start_offset) and conflict/pattern_features listed in different order
- **WHEN** Template Builder v2 canonicalizes and generates template_id
- **THEN** template_id MUST be identical because ordering is normalized prior to hashing
