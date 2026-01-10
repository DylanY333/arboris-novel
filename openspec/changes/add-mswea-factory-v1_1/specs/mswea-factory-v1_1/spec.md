## ADDED Requirements
### Requirement: Factory LaunchAgent Generator v1 (Print-only)
The system SHALL provide a print-only generator that emits per-project LaunchAgent plist contents
and install/uninstall commands without executing them.

#### Scenario: Generate print-only schedule artifacts
- **WHEN** the user runs `python3 scripts/tools/mswea_factory_launchagent_gen_v1.py --factory-root <path>`
- **THEN** the output includes deterministic key lines: `FACTORY_ROOT`, `PROJECTS_ACTIVE`, `LAUNCHAGENT_COUNT`, `PRINT_ONLY=1`
- **AND** the output includes, per active project, `PROJECT_ID`, `PLIST_NAME`, `PLIST_PATH_SUGGESTED`, `INSTALL_CMD`, `UNINSTALL_CMD`, and `EXEC_CMD`
- **AND** no `launchctl` commands are executed
- **AND** no files are written to `~/Library/LaunchAgents`
- **AND** no sudo is invoked

#### Scenario: Dry-run by default
- **WHEN** the generator is executed without an explicit apply flag
- **THEN** it SHALL operate in print-only mode

### Requirement: Factory Dashboard v2 Aggregation
The system SHALL generate a factory dashboard v2 in both Markdown and JSON under the factory root.

#### Scenario: Aggregate per-project summaries
- **WHEN** the user runs `python3 scripts/tools/mswea_factory_dashboard_v2.py --factory-root <path>`
- **THEN** it SHALL write `dashboards/factory_dashboard_v2.md` and `dashboards/factory_dashboard_v2.json`
- **AND** the outputs SHALL include a header with a timestamp
- **AND** the outputs SHALL include a summary table with `project_id`, `status`, `reason`, `next_ready_top5_count`, and `blocked_count`

#### Scenario: Include per-project drilldown
- **WHEN** project artifacts exist under the factory root
- **THEN** the dashboard SHALL include:
  - Next READY Top 5 tasks (from roadmap snapshot when present)
  - BLOCKED tasks and missing deps (when present)
  - Latest weekly report path (when present)
  - Local exec audit tail (last 5 events when present)

### Requirement: Guard Requirements
Guard scripts SHALL source the preamble and neutralize pytest addopts via `-o addopts=`.

#### Scenario: Guard execution
- **WHEN** guards are executed
- **THEN** they SHALL source `scripts/guards/_lib/mswea_guard_preamble_v1.sh`
- **AND** they SHALL run pytest with `python3 -m pytest -q -o addopts= ...`
