## ADDED Requirements
### Requirement: Entry-Level-Canonical-Key
The intake layer SHALL compute a canonical_key for each candidate using deterministic normalization of task_type, source, and payload hash.

#### Scenario: Deterministic canonical key
- **GIVEN** two intake candidates with identical normalized task_type, source, and payload
- **WHEN** the canonical_key is computed
- **THEN** it SHALL be identical for both candidates.

### Requirement: Entry-Level-DeDup-Enforcement
The intake layer SHALL enforce de-duplication before enqueue and SHALL reject duplicates without entering the queue.

#### Scenario: Reject duplicate before enqueue
- **GIVEN** a canonical_key already recorded in the canonical index
- **WHEN** an identical candidate is ingested again
- **THEN** the intake layer SHALL reject it and SHALL NOT enqueue it.

### Requirement: Canonical-Index-Audit
The system SHALL record first-seen canonical keys in a canonical index at `artifacts/canonical_index/index.json` with auditable metadata.

#### Scenario: Record first-seen entry
- **GIVEN** a new canonical_key not present in the index
- **WHEN** the intake layer accepts the candidate
- **THEN** it SHALL add a record with `first_task_id`, `first_seen_at`, `source`, and `task_type`.
