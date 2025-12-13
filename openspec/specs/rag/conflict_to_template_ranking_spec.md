# Conflict Signals → Template Ranking Specification v1 (NS-RAG-046)

## 1. Purpose
- 定義如何將 Conflict Pattern Detector（NS-RAG-044）與 Conflict Ruleset Library（NS-RAG-044-B）的 conflict_signals/rule_evaluations 映射為 Template Ranking（NS-RAG-046）的 scoring component，確保模板排序能反映章節衝突張力與風險。
- 建立可追溯的 scoring & weighting 規則，支援多目標排序：pattern_features 適配度、衝突強度、模板品質與來源風險。

## 2. Scope & Interfaces
- Inputs: Template Library 模板（scene_type, beats, pattern_features, quality_score, source_refs）、conflict_signals + gate_state + normalized_score（來自 Detector/Ruleset）、Pattern Miner/CE 的 pattern_features coverage。
- Outputs: `template_scores[]`（包含 conflict_weighted_score、pattern_feature_score、quality/reliability 貢獻、penalties、trace），供 Template Ranking API/Orchestrator v3 消費。
- Boundaries: 不修改 Orchestrator/StoryEngine 邏輯；僅定義排序規則與 API 輸出欄位（spec-only）。

## 3. Conflict Signal Weight Mapping
- 衝突 taxonomy 至權重：character-vs-character 0.22、character-vs-self 0.15、character-vs-environment/force 0.14、character-vs-system/institution 0.16、power-imbalance 0.18、threat-counteraction chain 0.15（可由 Ruleset profile 覆寫）。
- Gate 驗證：強衝突 (gate=strong) 直接使用 normalized_score；弱衝突 (gate=weak) ×0.75；degraded/CE-missing ×0.6 並標記 penalty。
- Coverage bonus：若 beats 中有 ≥2 連續 escalation 或 cumulative_flag=true，conflict_score ×1.1 上限 1.0；若 scene_type=confrontation/reveal 且缺強衝突，觸發 penalty。

## 4. Multi-Objective Scoring (Spec-only)
- Components (0–1 normalized):
  - `pattern_feature_score`: Template Library pattern_features 與檢索意圖/scene_type 覆蓋度。
  - `conflict_score`: 依上節權重聚合後的張力分數（含 gate/coverage 調整）。
  - `quality_reliability_score`: quality_score 正規化 + source_refs 信賴度（缺失/過期降權）。
  - `risk_penalties`: 缺衝突、衝突與 scene_type 不匹配、CE degraded/未對齊 beats。
- Proposed formula:  
  `total_score = 100 * (0.35*pattern_feature_score + 0.35*conflict_score + 0.20*quality_reliability_score + 0.10*context_match_score) - risk_penalties`
- `context_match_score` 由 Template Ranking API 接收的 intent/scene metadata（若缺則預設 0.6 並註記 penalty -3）。

## 5. Conflict Penalties & Downgrade Rules
- `low_conflict_penalty`: 當 scene_type 屬於 high-tension（confrontation, showdown, betrayal）但 conflict_score<0.45，扣 8 分並標記原因。
- `missing_threat_chain_penalty`: threat-counteraction 缺失且 taxonomy 出現 threat-only，扣 5 分。
- `power_misalignment_penalty`: power_delta 與 beats/emotional_valence trend 相反（衝突高潮卻 power_delta=0），扣 4 分並標記需重檢 actors。
- `coverage_gap_penalty`: beats 長度>6 但僅 1 條弱衝突，扣 6 分並將 conflict gate 標記 degraded。
- Penalties 可累加但 `total_score` 不可低於 0；所有 penalty 需寫入 trace。

## 6. Template Ranking API Outputs (Spec-only)
- `template_scores[]` item MUST 包含：template_id, scene_type, total_score, pattern_feature_score, conflict_score, quality_reliability_score, context_match_score, applied_penalties[], conflict_trace（taxonomy/gate/normalized_score/coverage_flag）、source_refs、weight_profile_id（來自 Ruleset）。
- API MUST 支援返回排序後前 K 筆與完整 trace，並標記 `degraded_reasons`（e.g., CE missing fear_weight, weak_conflict_only）。
- 若沒有可用衝突訊號，API SHALL 回傳 fallback（pattern_feature_score 為主）並強制加入 `conflict_absent=true` 的 penalty 條目。

## ADDED Requirements
### Requirement: Conflict-Signal-Weight-Mapping
Template Ranking MUST 將六類衝突 taxonomy 映射為權重（可由 Ruleset profile 覆寫），依 gate_state 調整 normalized_score 並計算 conflict_score，保留 coverage bonus 與 degraded 標記。

#### Scenario: Gate-weighted conflict score
- **WHEN** Detector 輸出 character-vs-character（normalized_score=0.8, gate=strong）與 threat-counteraction（normalized_score=0.6, gate=weak）
- **THEN** Ranking SHALL 計算 conflict_score = 0.22*0.8 + 0.15*0.6*0.75 = 0.2865，記錄 gate/weight_profile 並應用 coverage bonus 若 escalation 連續

### Requirement: Conflict-Penalty-Application
Template Ranking MUST 套用衝突懲罰：低衝突場景缺席、threat 缺 counteraction、power_delta 與情緒走勢不符、coverage 不足，並在 total_score 中扣分且寫入 trace。

#### Scenario: Low conflict downgrades confrontation template
- **WHEN** scene_type=confrontation 且 conflict_score=0.38、beats>6 但僅一條弱衝突
- **THEN** Ranking SHALL 套用 low_conflict_penalty(-8) + coverage_gap_penalty(-6)，將 total_score 下修並在 applied_penalties[] 中記錄原因與來源衝突訊號

### Requirement: Multi-Objective-Scoring
Template Ranking MUST 計算 total_score = 100*(0.35*pattern_feature_score + 0.35*conflict_score + 0.20*quality_reliability_score + 0.10*context_match_score) - risk_penalties，並 clamp 至 [0,100]，各 component 分值需可追溯。

#### Scenario: Score blended with conflict emphasis
- **WHEN** pattern_feature_score=0.7, conflict_score=0.85, quality_reliability_score=0.8, context_match_score=0.6，且 penalties=5
- **THEN** total_score SHALL = 100*(0.35*0.7 + 0.35*0.85 + 0.20*0.8 + 0.10*0.6) - 5 = 74.25，並輸出每個 component 與 penalty 來源

### Requirement: Template-Ranking-API-Outputs
Template Ranking API MUST 回傳排序後的 template_scores[]，內含 template_id、component scores、applied_penalties、conflict_trace（taxonomy/gate/coverage/power_delta/threat-chain）、source_refs、weight_profile_id，以及 degraded_reasons（若衝突訊號缺失或 CE degraded）。

#### Scenario: API response exposes traceability
- **WHEN** API 返回前 3 名模板
- **THEN** 每筆 SHALL 包含 total_score、pattern_feature_score、conflict_score、quality_reliability_score、context_match_score、applied_penalties[]、conflict_trace（含 gate_state/coverage_flag/threat_chain）、source_refs，並標註 degraded_reasons（若有）供 Orchestrator v3/StoryEngine 審計

### Requirement: Conflict-Trace-Lineage
Template Ranking MUST 保留 conflict_trace lineage：ruleset_version、weight_profile、source conflict_signals ids、gate_state、coverage flags 與 penalties，確保 rerank/audit 可重現。

#### Scenario: Trace links to ruleset and signals
- **WHEN** 某模板的排名受到 power-imbalance 衝突提升與 threat-counteraction 缺失懲罰影響
- **THEN** conflict_trace SHALL 標記 ruleset_version、使用的 weight_profile、signal ids/source_refs、gate_state=strong|weak、coverage_flag/cumulative_flag，以及 missing_threat_chain_penalty，供後續審核重放
