## ADDED Requirements
### Requirement: Station Pool Scheduler v1
The system SHALL provide a station pool planner for multi-station scheduling.

#### Scenario: Station plan outputs
- **WHEN** the user runs `python3 scripts/tools/mswea_factory_station_pool_v1.py --factory-root <path>`
- **THEN** it SHALL write `dashboards/station_plan_v1.json` and `dashboards/station_plan_v1.md`
- **AND** it SHALL print key lines `FACTORY_ROOT`, `STATIONS_TOTAL`, `STATIONS_ELIGIBLE`, `STATIONS_PLANNED`, `PLANNER_VERSION=v1`, `PLAN_STATUS=PASS`

### Requirement: Template Pack v1
The system SHALL provide template pack export/import tooling.

#### Scenario: Export/import templates
- **WHEN** the user runs `python3 scripts/tools/mswea_factory_template_pack_v1.py export --out <dir>`
- **THEN** it SHALL output `TEMPLATE_PACK_VERSION=v1` and `EXPORT_OK=1`
- **AND** import SHALL be safe and not overwrite existing `registry.json`

### Requirement: Guard Requirements
Guards SHALL source the preamble and run pytest with `-o addopts=`.

#### Scenario: Guard execution
- **WHEN** guards are executed
- **THEN** they SHALL source `scripts/guards/_lib/mswea_guard_preamble_v1.sh`
- **AND** they SHALL run `python3 -m pytest -q -o addopts= ...`
