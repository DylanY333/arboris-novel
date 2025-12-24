## ADDED Requirements
### Requirement: P0 tag=HEAD retag entrypoint
The system SHALL provide a script-only entrypoint that appends a new audit line to `docs/worklog/freeze_log.md` and retags the configured P0 tags to the current `HEAD`.

#### Scenario: Clean repo retag
- **WHEN** the repository is clean on `main` and the entrypoint is invoked
- **THEN** it MUST append a new line to `docs/worklog/freeze_log.md` without modifying prior lines
- **AND** it MUST retag all configured P0 tags to `HEAD`
- **AND** it MUST exit `0` after verifying each P0 tag points to `HEAD`

#### Scenario: Dirty repo
- **WHEN** the repository has uncommitted changes
- **THEN** the entrypoint MUST exit non-zero
- **AND** it MUST NOT retag or append to the worklog
