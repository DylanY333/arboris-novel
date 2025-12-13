# Conflict Pattern Ruleset Library Specification v1 (NS-RAG-044-B)

## 1. Purpose
- 定義可重用的 Conflict Pattern Ruleset Library，提供受控的衝突 taxonomy、rule operators、ML/heuristic 信號組合，供 Pattern Miner / Template Layer、Orchestrator v3（Intent-aware）、Evaluator（conflict_intensity）共用。
- 作為 NS-RAG-044 Conflict Pattern Detector 的延伸，抽象衝突判定規則為可配置的 ruleset，支援版本化、權重調整與 Template Layer 的 pattern_features 匯出。

## 2. Scope & Interfaces
- Inputs: Pattern Miner embeddings/clusters/beats、CE 矛盾/恐懼/觸發、Orchestrator intent cues、場景 metadata（scene_type/segment offsets）。
- Outputs: `conflict_ruleset`（六類 taxonomy 的 operators + thresholds + weight profiles）、`rule_evaluations`（per instance signals + scores + gate flags）、`pattern_features` enrichment（rule lineage + aggregated intensity）。
- Consumers: Pattern Miner / Template Layer（pattern_features）、Orchestrator v3（意圖-aware routing/重寫閾值）、Evaluator（conflict_intensity scoring）、Template Layer Glue。

## 3. Conflict Taxonomy Rule Sets（6 類）
- Controlled taxonomy = {character-vs-character, character-vs-self, character-vs-environment/force, character-vs-system/institution, power-imbalance, threat-counteraction chain}。
- 每類規則包含：
  - `pattern_operators`: span overlap、stance opposition、goal clash、escalation delta、power shift、threat→counteraction chain completion。
  - `ml_heuristics`: cue-based classifiers（dialogue aggression, self-doubt lexicons, systemic oppression mentions, environment hazard triggers）、embedding similarity to archetype vectors、dependency-based actor-role extraction。
  - `evidence_requirements`: 最少 span/actor/stance/intent 證據與 source_refs。
  - `thresholds`: confidence/coverage/consistency 閾值，允許弱衝突 vs 強衝突權重化。

## 4. Ruleset Structure & Versioning
- `ruleset_id`, `version`, `taxonomy_label`, `operator_bundle[]`, `ml_profile`, `weight_profile`, `gate_profile`, `source_refs`, `lineage`（對應 Detector/CE）。
- Operators可組合：AND（must/should）、OR（fallback）、NOT（抑制假陽性，如 misaligned actors）。
- Versioned profiles：`default`, `high-recall`, `high-precision`, `intent-tuned`（依 Orchestrator intent 調整 weight/gate）。

## 5. Signal Weighting Strategy（Spec-only）
- Base weights：lexical/stance cues 0.25、actor-role consistency 0.25、power_delta 0.2、threat→counteraction completion 0.2、alignment to beats/scene_type 0.1（可在 profile 中調整）。
- Weight aggregation：加權和 → `raw_score`；應用 penalty（conflict actor mismatch, weak evidence, CE degraded）→ `normalized_score` in [0,1]。
- Intent-aware tuning：Orchestrator v3 提供 intent (`escalation`, `introspection`, `systemic critique`, `survival`)；weight_profile 將對應提高特定 operators（例如 introspection 提高 character-vs-self/goal clash）。

## 6. Gate Rules（強弱衝突、累積衝突）
- `strong_conflict_gate`: normalized_score ≥ 0.72 且 evidence_requirements 完整，power_delta 或 threat→counteraction 必須存在。
- `weak_conflict_gate`: normalized_score ∈ [0.45,0.72) 或 evidence 部分缺失（標記 degraded）；允許交由 Template Layer/Evaluator 降權使用。
- `cumulative_conflict_gate`: 章節/scene 內多個 weak/strong 衝突累積，若 Σ normalized_score ≥ 1.2 或連續 2 個以上 beats 呈現 escalation_delta>0，升級為 cumulative 強衝突。
- Gate failure 行為：標記 gate_profile.failure_reason，提供 remediation（增加 cues、調整 intent profile、強化 actor 對齊）。

## 7. Template Layer Export Mapping
- 將 `rule_evaluations` 轉換為 Template Layer 的 `pattern_features`：
  - `feature_id`, `taxonomy_label`, `rule_ids`, `actors/roles`, `stakes/fear_weight`, `tension_gradient`, `power_delta`, `threat_counteraction_chain`, `confidence`, `gate_state`, `intent_profile_used`, `source_refs`.
  - Enrichment: attach `ruleset_version`, `weight_profile`, `cumulative_flag`, `orchestrator_intent_ref`, `evaluator_expectation`（供 conflict_intensity 評分）。

## 8. Library Management & Reuse
- Ruleset Library MUST 支援查詢/載入 by taxonomy_label + version + intent profile，並允許追加 heuristic weight 調整（e.g., domain-specific lexicons）。
- Orchestrator v3 可以選擇 profile 並覆寫 gating 閾值，但需在 lineage 中記錄。
- Evaluator 可讀取 rule_evaluations 與 gate_state 作為 conflict_intensity score feature。

## ADDED Requirements
### Requirement: ConflictRuleset-Library-Structure
Ruleset Library MUST 將六類衝突 taxonomy 的 operators/heuristics/thresholds/weight_profile 封裝為 versioned `conflict_ruleset`，並可供 Pattern Miner/Template Layer/Orchestrator v3/Evaluator 查詢與載入。

#### Scenario: Ruleset retrieved with version and intent profile
- **WHEN** Orchestrator v3 以 intent=`escalation` 查詢 character-vs-character 規則
- **THEN** Library SHALL 返回對應 taxonomy 的 ruleset（包含 operators、ml_profile、gate_profile、weight_profile），標明 version 與 intent-tuned profile，供後續 detector 評分使用

### Requirement: ConflictRuleset-Weighting-Strategy
Ruleset Library MUST 定義加權策略：基權重（lexical/stance, actor-role consistency, power_delta, threat→counteraction, beat/scene alignment）、懲罰項（actor mismatch, evidence 缺失, CE degraded），並輸出 normalized_score 與 profile 名稱。

#### Scenario: Normalized score computed with penalties
- **WHEN** Detector 評估一條 power-imbalance 衝突且 actors 對齊但 CE 缺失
- **THEN** Ruleset weighting SHALL 先計算 base raw_score，再套用 CE degraded penalty，輸出 normalized_score<raw_score 並附上 `weight_profile=default`、penalty 標記

### Requirement: ConflictRuleset-Gates
Ruleset Library MUST 提供 strong_conflict_gate、weak_conflict_gate、cumulative_conflict_gate 的閾值與必要證據描述；gate_state SHALL 在 rule_evaluations 中回寫原因與 remediation。

#### Scenario: Weak conflict escalates to cumulative strong
- **WHEN** 同一章節累積多條 weak_conflict（normalized_score=0.5/0.55）且 beats 顯示 escalation_delta>0
- **THEN** cumulative_conflict_gate SHALL 標記升級為 strong 等級，輸出 cumulative_flag=true、gate_state=strong 並描述累積邏輯

### Requirement: ConflictRuleset-TemplateLayer-Mapping
Ruleset Library MUST 將 rule_evaluations 轉換為 Template Layer `pattern_features`，包含 rule lineage（ruleset_version/rule_ids）、taxonomy_label、actors/roles、stakes/fear_weight、tension_gradient、power_delta、threat→counteraction chain、confidence、gate_state、intent_profile_used、source_refs。

#### Scenario: Pattern features enriched with rule lineage
- **WHEN** 一條 threat-counteraction 衝突通過 strong_conflict_gate
- **THEN** Library SHALL 輸出 pattern_feature，附 rule_ids/ ruleset_version、threat→counteraction chain id、power_delta、confidence、gate_state=strong、intent_profile_used，供 Template Layer Glue 與 Evaluator 消費

### Requirement: ConflictRuleset-Library-Manageability
Ruleset Library MUST 支援 versioned profile lifecycle（default/high-recall/high-precision/intent-tuned）、允許 domain-specific lexicon/threshold 覆寫，且在 lineage 中記錄 Orchestrator/Evaluator 的覆寫決策。

#### Scenario: Intent-tuned override recorded in lineage
- **WHEN** Orchestrator v3 為 introspection 場景載入 intent-tuned profile 並降低 strong_conflict_gate 至 0.68
- **THEN** Library SHALL 接受此覆寫、回寫 lineage（包含 profile 名稱、覆寫閾值、呼叫來源），並將此狀態附於 rule_evaluations/pattern_features 供審計
