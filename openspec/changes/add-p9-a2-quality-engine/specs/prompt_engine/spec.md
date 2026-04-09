## ADDED Requirements

### Requirement: Proposed Quality Constraint Block Interface
The system SHALL freeze `build_quality_constraint_block(engine_id, chapter_index)` as a proposed future interface only. This change SHALL NOT implement the function.

#### Scenario: Prompt interface remains proposal-only
- **WHEN** this change is validated
- **THEN** the quality constraint block SHALL exist only as a documented future interface and no runtime prompt code SHALL be introduced

### Requirement: Weak Quality Guidance Only
The future `build_quality_constraint_block(...)` contract SHALL be limited to weak quality guidance such as strengthening emotional connection, increasing progression density, and avoiding hollow phrasing.

#### Scenario: Quality guidance supplements rather than controls
- **WHEN** a future revision-driven prompt includes the quality constraint block
- **THEN** the block SHALL express weak guidance only and SHALL NOT become a template-style hard controller

### Requirement: Revision-Driven Injection Only
The future quality constraint block SHALL be tied only to the existing revision-driven injection lane.

#### Scenario: No new prompt lane is introduced
- **WHEN** future `P9-A2` prompt guidance is added
- **THEN** it SHALL use the existing revision-driven injection path and SHALL NOT create a new prompt entry lane or transport surface

### Requirement: Opening Engine Behavior Must Not Be Overridden
The future quality constraint block MUST NOT override or replace `P9-A1` opening-engine behavior.

#### Scenario: Opening engine remains first gate authority
- **WHEN** future `P9-A2` quality guidance and existing opening-engine guidance coexist
- **THEN** the quality block SHALL behave as a secondary constraint and SHALL NOT replace opening-engine objectives, milestones, or gating authority

### Requirement: Prompt Source Files Must Remain Untouched
Future `P9-A2` prompt guidance MUST NOT require prompt source file mutation and MUST NOT become a new prompt-control layer.

#### Scenario: Prompt source mutation is requested
- **WHEN** future implementation would need to edit prompt source files to make `P9-A2` work
- **THEN** the work SHALL stop and be treated as out of scope for this capability rather than mutating prompt source files
