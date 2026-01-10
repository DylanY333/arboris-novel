## ADDED Requirements
### Requirement: Factory Janitor v1 (Retention Cleanup)
The system SHALL provide a janitor CLI to report and optionally delete retention candidates.

#### Scenario: Print-only cleanup report
- **WHEN** the user runs `python3 scripts/tools/mswea_factory_janitor_v1.py --factory-root <path>` without APPLY
- **THEN** it SHALL run in print-only mode and NOT delete files
- **AND** it SHALL write reports to `dashboards/janitor_report_v1.md` and `dashboards/janitor_report_v1.json`
- **AND** it SHALL print key lines `FACTORY_ROOT`, `JANITOR_MODE`, `RETENTION_DAYS`, `CANDIDATES`, `DELETED`

#### Scenario: Apply deletion with explicit flag
- **WHEN** the user runs the janitor with `APPLY=1`
- **THEN** it SHALL delete only rolling retention candidates
- **AND** it SHALL never delete protected paths

### Requirement: Factory Daemon v1 (DRY_RUN Loop)
The system SHALL provide a foreground daemon loop that runs per-project steps without git writes.

#### Scenario: One-shot run by default
- **WHEN** the user runs `python3 scripts/tools/mswea_factory_daemon_v1.py --factory-root <path>`
- **THEN** it SHALL execute one cycle and exit
- **AND** it SHALL append to `dashboards/daemon_log_v1.jsonl`
- **AND** it SHALL print key lines `DAEMON_MODE`, `INTERVAL_SECONDS`, `PROJECTS_TOTAL`, `PROJECTS_ACTIVE`, `CYCLE_RESULT`

#### Scenario: Loop mode with interval
- **WHEN** the user runs with `--loop --interval-seconds <n>`
- **THEN** it SHALL loop with the requested interval

### Requirement: Guard Requirements
Guards SHALL source the preamble and run pytest with `-o addopts=` for neutrality.

#### Scenario: Guard execution
- **WHEN** guards are executed
- **THEN** they SHALL source `scripts/guards/_lib/mswea_guard_preamble_v1.sh`
- **AND** they SHALL run `python3 -m pytest -q -o addopts= ...`
