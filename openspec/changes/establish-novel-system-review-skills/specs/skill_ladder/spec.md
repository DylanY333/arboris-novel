## ADDED Requirements

### Requirement: Layered Novel System review skills
The system SHALL provide a 12-skill review ladder grouped into `L1`, `L2`, and `L3`.

#### Scenario: Skills are cataloged by layer
- **WHEN** the main repo skill catalog is generated
- **THEN** it lists all 12 skills with their layer, purpose, outputs, prerequisites, and delegation boundaries

### Requirement: Mode-gated release behavior
The system SHALL enforce `blocked_mode`, `advisory_mode`, and `authoritative_mode` consistently across the skill ladder.

#### Scenario: Lower-layer truth is missing
- **WHEN** a skill lacks its prerequisite truth inputs
- **THEN** it MUST downgrade to `blocked_mode` rather than infer a verdict

#### Scenario: L2 only has partial L1 truth
- **WHEN** an L2 skill runs without all required L1 reports being green
- **THEN** it MAY run only in `advisory_mode`

### Requirement: Common report contract
Every released skill SHALL emit reports using the shared top-level report envelope.

#### Scenario: A deterministic skill emits JSON
- **WHEN** a skill writes its report
- **THEN** the report includes `schema`, `generated_at_utc`, `repo_root`, `skill_id`, `skill_version`, `target`, `mode`, `status`, `evidence`, `gaps`, `recommendations`, and `blocked_reasons`

### Requirement: L3 must remain evidence-bound
L3 skills SHALL fail closed when relevant lower-layer truth is red and SHALL NOT invent evidence.

#### Scenario: Multi-Agent Audit runs
- **WHEN** Multi-Agent Audit receives lower-layer reports
- **THEN** it synthesizes only those reports and MUST NOT generate new evidence

### Requirement: Plane-first phased governance
The system SHALL source-import the full skill ladder governance program to Plane before promotion waves begin.

#### Scenario: Plan drift is prevented
- **WHEN** the skill ladder program is initialized
- **THEN** all 17 families exist in Plane source form before any family is promoted

### Requirement: Cross-family promotion depends on QA truth
Downstream family `SPEC-*` cards SHALL unlock from predecessor family QA truth, not from parent tracking cards.

#### Scenario: A later family waits on an earlier family
- **WHEN** cross-family dependencies are generated
- **THEN** the authoritative predecessor is `QA-<PREDECESSOR_FAMILY>-IMPL-v1`
- **AND** parent tracking cards MUST NOT be used as unlock dependencies

### Requirement: Intra-wave SPEC chaining is serialized by QA truth
Within a promoted wave, later family `SPEC-*` cards SHALL wait for the previous family QA truth.

#### Scenario: Multiple families are promoted in the same wave
- **WHEN** a wave contains more than one family
- **THEN** only the first family `SPEC-*` card may unlock from prior-wave prerequisites alone
- **AND** each later family `SPEC-*` card MUST also depend on the previous family `QA-*` truth
