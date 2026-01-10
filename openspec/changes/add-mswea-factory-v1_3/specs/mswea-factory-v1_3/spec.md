## ADDED Requirements
### Requirement: Decision Inbox v1
The system SHALL generate a deterministic human decision inbox from factory data.

#### Scenario: Produce inbox outputs
- **WHEN** the user runs `python3 scripts/tools/mswea_factory_decision_inbox_v1.py --factory-root <path>`
- **THEN** it SHALL write `dashboards/decision_inbox_v1.md` and `dashboards/decision_inbox_v1.json`
- **AND** it SHALL include summary counts: `DECISIONS_TOTAL`, `DECISIONS_BLOCKED`, `DECISIONS_FAIL`, `DECISIONS_POLICY_REQUIRED`
- **AND** per item fields: `project_id`, `severity`, `reason`, `suggested_next_step`, `evidence_refs`

#### Scenario: Deterministic ordering
- **WHEN** multiple items are present
- **THEN** they SHALL be sorted by severity (POLICY_REQUIRED > FAIL > BLOCKED), then project_id, then stable key

### Requirement: Apply Window v1
The system SHALL provide an apply window gate that produces a plan and audit record.

#### Scenario: Blocked by default
- **WHEN** `APPLY_WINDOW` is unset
- **THEN** it SHALL output a plan with status `BLOCKED` and exit code 0

#### Scenario: Ready when gate open
- **WHEN** `APPLY_WINDOW=1` and the project is allowlisted
- **THEN** it SHALL output a plan with status `READY`
- **AND** if `--run-apply` is set, it SHALL invoke local exec with `MSWEA_LOCAL_EXEC_APPLY=1` and mark status `RAN`

#### Scenario: Apply window outputs
- **WHEN** the tool runs
- **THEN** it SHALL write `dashboards/apply_window_plan_v1.json` and append to `dashboards/apply_window_audit_v1.jsonl`
- **AND** it SHALL print key lines `FACTORY_ROOT`, `APPLY_WINDOW`, `PROJECT_ALLOWLIST_COUNT`, `PLAN_STATUS`

### Requirement: Guard Requirements
Guards SHALL source the preamble and run pytest with `-o addopts=` for neutrality.

#### Scenario: Guard execution
- **WHEN** guards are executed
- **THEN** they SHALL source `scripts/guards/_lib/mswea_guard_preamble_v1.sh`
- **AND** they SHALL run `python3 -m pytest -q -o addopts= ...`
