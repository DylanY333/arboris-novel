## ADDED Requirements
### Requirement: Decision Router v1 (Suggest-only)
The system SHALL produce a suggest-only decision router output.

#### Scenario: Router outputs
- **WHEN** the user runs `python3 scripts/tools/mswea_factory_decision_router_v1.py --factory-root <path>`
- **THEN** it SHALL write `dashboards/decision_router_v1.md` and `dashboards/decision_router_v1.json`
- **AND** it SHALL include categories plus a Top 3 Today section
- **AND** it SHALL print key lines `FACTORY_ROOT`, `ROUTER_VERSION=v1`, `TOTAL_ITEMS`, `TOP3_COUNT`, `SUGGEST_ONLY=1`, `POLICY_ROUTER_V1=PASS`

### Requirement: Registry Federation v2
The system SHALL support optional multi-station configuration per project.

#### Scenario: Registry v2 support
- **WHEN** a project entry contains `stations`
- **THEN** healthcheck and daemon SHALL be station-aware (read-only)

### Requirement: Guard Requirements
Guards SHALL source the preamble and run pytest with `-o addopts=`.

#### Scenario: Guard execution
- **WHEN** guards are executed
- **THEN** they SHALL source `scripts/guards/_lib/mswea_guard_preamble_v1.sh`
- **AND** they SHALL run `python3 -m pytest -q -o addopts= ...`
