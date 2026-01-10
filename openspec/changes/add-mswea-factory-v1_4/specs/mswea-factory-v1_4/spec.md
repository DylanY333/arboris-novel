## ADDED Requirements
### Requirement: Daemon LaunchAgent Generator v1
The system SHALL provide a print-only LaunchAgent generator for running the factory daemon on a schedule.

#### Scenario: Generate daemon LaunchAgent
- **WHEN** the user runs `python3 scripts/tools/mswea_factory_daemon_launchagent_gen_v1.py --factory-root <path>`
- **THEN** it SHALL print key lines `FACTORY_ROOT`, `PRINT_ONLY=1`, `PLIST_NAME`, `INSTALL_CMD`, `UNINSTALL_CMD`, `EXEC_CMD`
- **AND** it SHALL NOT run `launchctl` or write to `~/Library/LaunchAgents`

### Requirement: Decision Inbox Actions v1
The system SHALL generate actionable templates for decision inbox items.

#### Scenario: Produce action templates
- **WHEN** the user runs `python3 scripts/tools/mswea_factory_decision_inbox_actions_v1.py --factory-root <path>`
- **THEN** it SHALL write `dashboards/decision_inbox_actions_v1.md` and `dashboards/decision_inbox_actions_v1.json`
- **AND** it SHALL include templates for healthcheck, dashboard v2, apply window plan, and run apply
- **AND** it SHALL print key lines `FACTORY_ROOT`, `ACTIONS_TOTAL`, `POLICY_ACTIONS_V1=PASS`

### Requirement: Guard Requirements
Guards SHALL source the preamble and run pytest with `-o addopts=`.

#### Scenario: Guard execution
- **WHEN** guards are executed
- **THEN** they SHALL source `scripts/guards/_lib/mswea_guard_preamble_v1.sh`
- **AND** they SHALL run `python3 -m pytest -q -o addopts= ...`
