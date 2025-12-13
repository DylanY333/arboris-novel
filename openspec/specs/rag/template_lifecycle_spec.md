# Template Lifecycle & Versioning Specification v1 (NS-RAG-047)

## 1. Purpose & Scope
- 定義 Template Layer 的生命週期治理（draft → active → deprecated → regenerated → archived），提供可審計的版本規則與跨模組契約。
- 聚焦治理與契約：不變更 Template schema、不新增欄位、不描述 Ranking 算法或 beat/conflict 抽取細節。
- 與 NS-RAG-045（Builder v2）、NS-RAG-046（Template Ranking）、NS-RAG-015（Orchestrator v3）一致，避免語意衝突。

## 2. Lifecycle States & Transitions
- States:
  - `draft`: 新產出的候選模板，尚未供選用。
  - `active`: 可供 Ranking/Orchestrator 消費的唯一正式狀態。
  - `deprecated`: 已下架、待再生或淘汰的舊版；僅在缺少 active 時可做受控 fallback。
  - `regenerated`: 再生成審核中的過渡狀態；不可選用，通過審核後成為新的 active。
  - `archived`: 永久封存，禁止任何選用；僅保留溯源。
- Allowed transitions:
  - create → draft
  - draft → active
  - active → deprecated
  - deprecated → regenerated
  - regenerated → active
  - deprecated → archived
- Forbidden transitions (non-exhaustive, apply strict denial):
  - archived → any (including active/draft/regenerated/deprecated)
  - active → draft, active → regenerated (需先經 deprecated)
  - regenerated → deprecated, regenerated → draft
  - draft → archived (必須先 active→deprecated 流程)

## 3. Deterministic Versioning Rules
- Version format: `vN` where N is a positive integer starting at 1; purely numeric comparison (v10 > v9), no lexical ordering.
- Increment rules:
  - Initial publication: first active version MUST be `v1`.
  - Regeneration that supersedes a deprecated version MUST increment by +1 (e.g., v2 → v3); no skipping or reuse.
  - Parallel drafts for the same template_id MUST resolve to a single next integer; collisions are resolved by deterministic ordering (earliest approved regeneration wins v{n+1}, later ones must bump again).
- Determinism & auditability: version strings are immutable once published; comparisons use numeric N only, not string sort.

## 4. template_id and Version Relationship
- `template_id` = 穩定家族身份；跨版本保持不變。
- `version` = 在同一 template_id 下的修訂序號，遵循 §3 規則。
- Registry key（可選）: `template_id:vN`（固定小寫 v，無空白），供查詢/日志使用；不影響既有 schema。
- 禁止改變 template_id 語意或以 version 取代 template_id；兩者組合才唯一標識實例。

## 5. Regeneration Triggers & Governance
- Triggers (任一成立即需啟動再生流程):
  - Pattern drift（模式與來源語料或設定偏移）
  - Quality drop（Evaluator/回歸訊號顯著下降）
  - Manual trigger（Architect/PM 決策）
- Spec-level必備 audit/log 欄位（不新增 schema 欄位；由治理層記錄）:
  - `drift_reason`: {pattern_drift | quality_drop | manual}
  - `triggered_by`: {human | system} + principal id if available
  - `timestamp`: ISO8601
  - `supersedes`: 上一個 template_id:vN
- Canonical regeneration flow:
  1) 將現行 active 標記為 deprecated。
  2) 產生新的 draft（regenerated pipeline 輸出）。
  3) 審核/評估通過後轉為 regenerated → active，版本號 +1。
  4) 原 deprecated 可依策略封存為 archived 或保留 deprecated 作為短期 fallback。

## 6. Usage Rules by State
- Ranking（NS-RAG-046）MUST 僅對 `active` 模板計算/輸出排序；其他狀態不可進入排名。
- Orchestrator v3（NS-RAG-015）:
  - MUST NOT 選用 `archived` 或 `regenerated`。
  - MUST 選用每個 template_id 的最新 `active` 版本；若僅有 deprecated，允許一次性受控 fallback，並記錄降級原因與再生指令。
  - MUST 在 trace log 中記錄 `template_id` 與 `version`。
- Deprecated usage: 僅在無 active 可用時允許暫時使用，並觸發 regeneration 任務；不得長期默認選用。
- Regenerated usage: 視為審核中，禁止被 Orchestrator/Ranking 選用直到轉為 active。
- Archived usage: 永遠不可選用，僅允許 lineage 查詢。

## 7. Cross-Module Contracts (Spec-only)
- Template Builder v2（NS-RAG-045）: 產生模板時 MUST 指派 template_id、version（依 §3）、state（初始 draft），並寫入治理層需要的 audit log；不得擴充模板 schema。
- Template Ranking（NS-RAG-046）: 僅接受 state=active 的模板作為輸入，拒絕其他狀態並回報狀態錯誤。
- Orchestrator v3（NS-RAG-015）: 需檢查 state，排除 archived/regenerated，偏好最新 active，同步記錄選擇的 template_id+version 於 orchestrator_context/trace。
- Debug / Provenance: 系統 MUST 能追溯 template_id 的全版本鏈（v1..vN）、每次 regeneration 的 drift_reason/triggered_by/timestamp/supersedes，支援審計與回放。

## ADDED Requirements
### Requirement: Versioning-Deterministic-Numeric
Template versions MUST follow the `vN` numeric scheme (N≥1), increment by exactly +1 on each approved regeneration, and compare by numeric N only.

#### Scenario: Numeric ordering and increment
- **GIVEN** a template_id with active version v2
- **WHEN** a regeneration is approved
- **THEN** the new version SHALL be v3 (not v2a or other strings), and any ordering between v3 and v10 SHALL use numeric comparison so v10 > v3

### Requirement: Lifecycle-State-Transitions
Template lifecycle transitions MUST adhere to the allowed graph (create→draft→active→deprecated→regenerated→active or deprecated→archived) and forbid archived→any and active→regenerated without deprecation.

#### Scenario: Forbidden jump from archived
- **WHEN** a template is in archived state
- **THEN** any request to move it to active/draft/regenerated/deprecated SHALL be rejected; revival requires a new template_id family

### Requirement: Regeneration-Governance-Flow
Regeneration MUST be initiated by pattern_drift, quality_drop, or manual triggers, mark the current active as deprecated, produce a draft candidate, and only promote to active after review, logging drift_reason/triggered_by/timestamp/supersedes.

#### Scenario: Quality drop triggers regen
- **GIVEN** evaluator signals indicate quality_drop for template_id=t123 v4
- **WHEN** regeneration starts
- **THEN** v4 SHALL become deprecated, a draft candidate SHALL be created with supersedes=t123:v4 and drift_reason=quality_drop, and upon approval the candidate SHALL become regenerated then active as v5

### Requirement: Orchestrator-Usage-By-State
Orchestrator v3 MUST select only active templates, prefer the latest version per template_id, refuse archived/regenerated, and may only use deprecated as a fallback when no active version exists, recording the downgrade and triggering regeneration.

#### Scenario: Deprecated fallback with trace
- **GIVEN** template_id=t555 has no active version and only deprecated v2
- **WHEN** Orchestrator v3 needs a template
- **THEN** it MAY select v2 once, record state=deprecated and template_id=t555:v2 in orchestrator_context with a regen request, and MUST refuse any archived/regenerated candidates

### Requirement: Ranking-State-Gate
Template Ranking MUST gate inputs by lifecycle state, accepting only active templates and rejecting deprecated/regenerated/archived/draft with a state error.

#### Scenario: Non-active candidate rejected
- **WHEN** Template Ranking receives a candidate with state=regenerated
- **THEN** it SHALL skip scoring, emit a state error, and NOT include the candidate in ranked outputs

### Requirement: Lineage-Provenance-Traceability
The system MUST preserve lineage across template_id versions, including version chain, supersedes links, and regeneration audit fields, enabling Debug/Provenance to reconstruct the full history.

#### Scenario: Provenance query spans versions
- **WHEN** a debug query asks for the lineage of template_id=t999
- **THEN** the system SHALL return versions v1..v4 with their states, supersedes references, drift_reason/triggered_by/timestamp entries, and identify v4 as the latest active (if applicable) without needing schema changes

## Delta Notes (v1.1) — Policy Expansion
- Lifecycle state extension — archived:
  - Archived represents final retirement of a template version after it has remained deprecated for the defined cooling-off period or has been superseded by a stable active successor; archived is irreversible (archived → any other state is forbidden).
  - Orchestrator MUST NOT select archived templates, and deprecated→archived is the only allowed entry into archived.
  - Regeneration continues to occur from deprecated, and archived keeps lineage-only visibility.
- Version format — freeze representation & external key:
  - Version representation is LOCKED to `vN` (N = positive integer); comparisons are numeric on N (v10 > v2), never lexical.
  - `template_id` remains the stable family identity; `version` is scoped within a `template_id`.
  - External key is ALLOWED as `template_id:vN` (lowercase `v`, no spaces) for registry/log/trace references; no schema change implied.
- Regeneration workflow & integration:
  - Triggers may be human or system.
  - Drift reason taxonomy (spec-level): {pattern_drift, ce_drift, quality_drop, market_drift, manual}.
  - Registry logging fields for regeneration events (spec-level): regeneration_timestamp, triggered_by, drift_reason; continue to record supersedes.
  - State transition rule: deprecated → regenerated → active for the new version under the same template_id; the prior version stays deprecated or moves to archived per governance.
  - Orchestrator v3 trace MUST record template_id + version used; if a template version is deprecated, Orchestrator MUST fetch and use the latest active version before the next invocation.
  - Registry MUST retain historical versions and map deprecated/regenerated lineage.

### Requirement: Archived-Final-NonSelectable
#### Scenario:
- GIVEN a template_id where version v3 has spent the cooling period in deprecated and is moved to archived
- WHEN Orchestrator v3 evaluates candidates
- THEN it SHALL refuse any archived version and SHALL NOT permit archived → active/draft/regenerated transitions; a new template family is required for reactivation

### Requirement: Version-Format-Frozen-vN
#### Scenario:
- GIVEN template_id=t321 with versions v2 and v10
- WHEN comparing or selecting versions
- THEN the system SHALL use numeric comparison on N (so v10 > v2), enforce the `vN` format (no dots or suffixes), and any external reference SHALL use template_id:vN with lowercase v

### Requirement: Regeneration-Drift-Logging
#### Scenario:
- GIVEN a regeneration triggered by a system signal for ce_drift on template_id=t999 v4
- WHEN the regeneration event is recorded
- THEN the registry/log SHALL capture regeneration_timestamp, triggered_by=system, drift_reason=ce_drift, and the superseded version reference, before promoting the regenerated candidate to active

### Requirement: Orchestrator-Trace-Latest-Active
#### Scenario:
- GIVEN template_id=t777 where v5 is deprecated and v6 is active
- WHEN Orchestrator v3 executes a request
- THEN it SHALL record template_id=t777 and version=v6 in the trace and SHALL re-fetch the latest active version before use whenever the previously cached version becomes deprecated

## v1.x Delta — Deterministic template_id & Versioning (Appendix)
- 本節為對 v1 的補充說明，鎖定 template_id 與 version 的決定性規則，未改變既有 lifecycle state 定義。

### Deterministic template_id Rule
- template_id 仍為模板家族的穩定身份，不因版本或 state 改變；任何生成/再生 MUST 重建相同 family id。
- 決定性輸入構成（與 NS-RAG-045 Builder v2 已定義的 upstream signals 一致）：canonical(scene_type controlled vocab, lowercase/trim)、canonical(cluster_signature from source id + cluster id + offsets)、canonical(beats_signature ordered by start_offset with TOON intent/outcome/offsets)、canonical(conflict_taxonomy_signature using stable ids/slugs sorted asc)、canonical(pattern_features_signature using stable ids/slugs sorted asc，移除非語意欄位)。
- 組合順序與分隔：`scene_type|cluster_signature|beats_signature|conflict_taxonomy_signature|pattern_features_signature`，使用固定分隔符 `|` 串接後再套用既有 hash 算法；不可新增額外分隔或前後綴。
- 正規化：全部元件 MUST 先 lowercase/trim，未排序集合 MUST 排序（ids/slugs 升序），忽略純描述或格式差異；hash 碰撞時僅允許 deterministic salt（`-1`, `-2`, ...）追加於 canonical 表示後再 hash。
- 禁止 downstream 模組修改 template_id 規則或引入替代生成方法；若需變更 MUST 透過新 Delta。

### Version Field Format & Ordering
- Canonical version 格式鎖定為 `vN`（N 為正整數），唯一合法表示；禁止 `v1.1`、`1.0` 等混用格式。
- 排序與比較 MUST 採用數值比較 N（v10 > v2），不可用字串排序；跳號/回填禁止。
- template_id 為 family identity；version 為該 family 下不可變的修訂序號，可組合為 registry/log key `template_id:vN`（小寫 v，無空白）。

### Versioning and Lifecycle States
- Regeneration 表示在相同 template_id 下產生新版本：新的 draft/regenerated 候選通過審核後成為 active 並獲得下一個 vN；先前 active 留在 deprecated 或依治理轉 archived。
- deprecated/active/regenerated/archived 為 lifecycle states，不可被 version 值取代；version 僅標識修訂序列，state 表示可用性。
- 不引入新 state；僅補充 version 與既有 state 的關聯語意。

### Requirement: TemplateId-Deterministic-Composition
template_id MUST be reproducible from the canonical inputs (scene_type, cluster_signature, beats_signature, conflict_taxonomy_signature, pattern_features_signature) concatenated in the fixed order with `|` and hashed with the existing algorithm, allowing only deterministic salt when collisions occur.

#### Scenario: Rebuild template_id deterministically
- **GIVEN** two regeneration runs share identical canonicalized scene_type/cluster_signature/beats/conflict_signals/pattern_features inputs
- **WHEN** template_id is computed using the fixed concatenation order and existing hash + deterministic salt rules
- **THEN** both runs SHALL produce the exact same template_id, without downstream overrides or alternative key schemes

### Requirement: Version-Canonical-Numeric-Ordering
Version MUST stay in `vN` format with numeric comparison on N only; no alternate prefixes/suffixes/dot notation are valid.

#### Scenario: Numeric ordering enforced
- **GIVEN** versions v2 and v10 under the same template_id
- **WHEN** selecting the latest version
- **THEN** the system SHALL treat v10 as newer than v2 via numeric comparison on N, rejecting any `v2.0`/`2`/`v2a` representations

### Requirement: Regeneration-Creates-New-Version
Regeneration MUST create a new version under the same template_id, promote the regenerated candidate to active upon approval, and keep the prior active version in deprecated (or archived per governance); state names are unchanged.

#### Scenario: Regeneration with state separation
- **GIVEN** template_id=t111 has active v3 and is regenerated
- **WHEN** the regenerated candidate is approved
- **THEN** it SHALL become the new active v4, v3 SHALL move/stay in deprecated (or archived per policy), and no state value SHALL be written into the version field

## Delta v1.x — Version Increment Policy & Transition Matrix (MAJOR.MINOR freeze)
- Version format is LOCKED to `MAJOR.MINOR` where both MAJOR and MINOR are non-negative integers (e.g., `1.0`, `0.1`, `2.10`). Any other representation (e.g., `v1`, `1`, `1.0.0`, `1.a`) is invalid and MUST be rejected.
- Numeric ordering compares MAJOR first, then MINOR (e.g., `2.0` > `1.9`; `1.10` > `1.2`).
- next_version rule for regeneration is FROZEN: MINOR increments by +1, MAJOR remains unchanged (minor += 1; no other bump policy allowed under this Delta).
- Allowed lifecycle states are exactly {draft, active, deprecated, regenerated}; `archived` is NOT a valid state under this Delta and MUST NOT be produced or transitioned into.
- Allowed transitions (and only these):
  - draft → active
  - active → deprecated
  - deprecated → regenerated (creates a new version using next_version)
  - regenerated → active (promotion of the new version)
- Forbidden transitions (explicit denials):
  - active → regenerated (must go through deprecated first)
  - deprecated → active (without regeneration) is not permitted
  - any transition to `archived` (state not in the set)

### Requirement: Version-Format-Major-Minor-Frozen
Template versions MUST use MAJOR.MINOR numeric format; any other format SHALL be rejected.

#### Scenario: Reject invalid version strings
- **GIVEN** version strings `v1`, `1`, and `1.0.0`
- **WHEN** the system validates the version format
- **THEN** each SHALL be rejected as invalid because only MAJOR.MINOR numeric is allowed (e.g., `1.0` is valid)

### Requirement: Version-Compare-Numeric-Major-Then-Minor
Version comparisons SHALL sort by MAJOR first, then MINOR, both as integers.

#### Scenario: Numeric ordering by major then minor
- **GIVEN** versions `2.0`, `1.9`, and `1.10`
- **WHEN** selecting the latest
- **THEN** `2.0` is newer than `1.9`, and `1.10` is newer than `1.2`, using numeric (not lexical) comparison

### Requirement: Next-Version-Minor-Plus-One
Regeneration next_version SHALL increment MINOR by exactly +1 while keeping MAJOR unchanged.

#### Scenario: Minor bump on regeneration
- **GIVEN** a deprecated version `3.4` for template_id=t200
- **WHEN** regeneration completes
- **THEN** the new version SHALL be `3.5` (MAJOR unchanged, MINOR +1) and no alternative bump rule is permitted

### Requirement: Lifecycle-Transition-Matrix-Frozen
Lifecycle transitions SHALL be limited to {draft→active, active→deprecated, deprecated→regenerated, regenerated→active}; all other transitions are forbidden, and `archived` is not a state.

#### Scenario: Forbidden and allowed transitions
- **GIVEN** a template in state active
- **WHEN** an attempt is made to move directly to regenerated
- **THEN** it SHALL be rejected; conversely, moving active→deprecated is allowed, deprecated→regenerated is allowed (new version), regenerated→active is allowed, and any transition to archived is forbidden
