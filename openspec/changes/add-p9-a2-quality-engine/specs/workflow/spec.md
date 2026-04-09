## ADDED Requirements

### Requirement: P9-A2 Gate Positioning
The system SHALL define `P9-A2` as a deterministic proxy quality gate that runs after `P9-A1` opening validity checks and before a future revision loop pass decision.

#### Scenario: Opening-valid text still fails quality gate
- **WHEN** text satisfies the `P9-A1` opening gate but fails the future `P9-A2` deterministic proxy gate
- **THEN** the future loop contract SHALL treat the text as quality-invalid rather than assuming opening validity is sufficient

### Requirement: Proposed Quality Evaluation Interfaces
The system SHALL freeze the following proposed future interfaces without implementing them in this change: `evaluate_story_quality(chapter_text, engine_id, chapter_index)`, `detect_hollow_progress(chapter_text, engine_id, chapter_index)`, and `evaluate_commercial_viability(chapter_text, engine_id, chapter_index)`.

#### Scenario: Proposal remains implementation-free
- **WHEN** this change is reviewed
- **THEN** the interfaces SHALL be documented as proposed contracts only and no runtime implementation or test creation SHALL be present in this change

### Requirement: Deterministic Proxy Quality Dimensions
The future `evaluate_story_quality(...)` contract SHALL report deterministic proxy dimensions `hook_score`, `tension_score`, `clarity_score`, `coherence_score`, `emotional_impact_score`, `engine_alignment_score`, `human_feel_score`, and `overall_score`.

#### Scenario: Quality dimensions are frozen
- **WHEN** a future implementation is derived from this proposal
- **THEN** it SHALL treat the listed dimensions as deterministic textual proxies rather than semantic editorial judgments

### Requirement: Clarity Score Is Observational Only In V1
The future `clarity_score` dimension SHALL be reportable in v1 but MUST NOT independently fail the loop.

#### Scenario: Clarity is low without hard gate failure
- **WHEN** a future run reports low `clarity_score` while `hook_score`, `tension_score`, `coherence_score`, and `human_feel_score` remain above their hard fail thresholds
- **THEN** the loop SHALL report clarity as observational-only rather than failing solely on clarity

### Requirement: Hard Per-Dimension Fail Codes
The future implementation SHALL use hard per-dimension fail codes rather than relying on a single aggregate score. The frozen minimum fail codes are `LOW_QUALITY_DETECTED:HOOK_SCORE`, `LOW_QUALITY_DETECTED:TENSION_SCORE`, `LOW_QUALITY_DETECTED:COHERENCE_SCORE`, `LOW_QUALITY_DETECTED:HUMAN_FEEL_SCORE`, `HOLLOW_PROGRESS_DETECTED`, and `LOW_COMMERCIAL_VALUE`.

#### Scenario: Hard gates fail without aggregate ambiguity
- **WHEN** a future chapter violates one of the frozen hard fail dimensions or proxy checks
- **THEN** the loop SHALL fail closed using the matching frozen fail code instead of treating `overall_score` as the only authority

### Requirement: Hollow Progress Definition Is Frozen
The future `detect_hollow_progress(...)` contract SHALL define hollow progress as apparent motion without meaningful narrative delta, specifically meaning no meaningful state change, no risk increase, and no new usable information.

#### Scenario: Apparent motion is still hollow
- **WHEN** a chapter appears to move forward through surface actions but does not change state, increase risk, or reveal new usable information
- **THEN** the future detector SHALL classify the chapter as hollow progress rather than treating surface motion alone as quality progress

### Requirement: Commercial Viability Is Textual Proxy Only
The future `evaluate_commercial_viability(...)` contract SHALL be limited to observable textual proxies only: unresolved forward pull, meaningful cost or consequence carryover, and emotional stake visibility. It MAY report `has_pay_hook`, `has_reader_drive`, `has_emotional_pull`, and `commercial_score`, but MUST NOT claim predicted CTR, retention, monetization, or bestseller likelihood.

#### Scenario: Commercial output remains non-prophetic
- **WHEN** a future implementation reports commercial viability
- **THEN** it SHALL restrict itself to the frozen textual proxies and SHALL NOT represent the result as a market forecast

### Requirement: Contract-Safe Additive Placement
Future `P9-A2` outputs SHALL be attached additively only inside existing revision carriers, including `revision_decision_v1`, `payload_v3_next.revision_context`, `next_generation_result`, and `next_generation_result.payload_v3.revision_context`. Future implementation MUST NOT add a new top-level key to `run_revision_to_nextgen_loop()`.

#### Scenario: Quality outputs are attached without rewriting P8
- **WHEN** a future implementation emits quality outputs such as `quality_report_v1`
- **THEN** the outputs SHALL be attached only to the frozen additive carriers and SHALL NOT rewrite the existing outer loop return shape
