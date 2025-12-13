# Multi-DB Health Matrix Specification v1 (NS-QA-DB-003)

## 1. Purpose
- Define a provider-agnostic health matrix that reports DB connectivity, schema alignment, migration versioning, and critical configuration health for each supported provider in the NS-QA-DB-001 pipeline.
- Ensure alignment with NS-QA-DB-002 (Drift Detector) by consuming its results without redefining drift semantics, focusing instead on current health status and CI gating behavior.
- Provide a consistent output schema for CI dashboards, reports, and alerts to evaluate DB readiness across SQLite, MySQL, and future providers (e.g., Postgres) without changing drivers/ORM code.

## 2. Scope and Provider Matrix
- Providers covered: SQLite, MySQL, and optional Postgres as a template for future provider onboarding.
- The matrix treats each provider as a row entry with fixed health columns (`connectivity_status`, `schema_status`, `migration_status`, `config_status`, `overall_health`).
- Adding a provider SHALL reuse the same column set and status vocabulary; doing so requires a Spec update that documents provider-specific considerations without altering NS-QA-DB-002 drift definitions.
- Providers MAY be marked N/A when not enabled in the environment; the matrix SHALL still emit the full column set for consistency.

## 3. Health Categories
- `connectivity_health`: ability to establish a connection, basic latency/timeout expectations, and authentication reachability. It reports only current connectivity state and does not infer drift.
- `schema_health`: whether the live schema matches the expected versioned definition at runtime. Drift semantics remain owned by NS-QA-DB-002; this category reports current conformance (e.g., synced, partial, unknown).
- `migration_health`: alignment of applied migration version markers with the expected migration plan (e.g., head version present, no pending/unknown migrations). Does not redefine migration drift.
- `config_health`: critical DB settings health (e.g., charset/collation, pool size, isolation level, sql_mode) against the expected profile for the provider. Reports present-state health only.
- Category boundaries: drift detection is handled upstream by NS-QA-DB-002; this matrix consumes those findings (or their absence) to set statuses but does not introduce new drift types.

## 4. Health Matrix Output Schema
- `health_matrix_report.json` SHALL use the same unified DBQA report schema as `drift_report.json` so a single parser can consume both without branching.
- Entry fields (REQUIRED unless noted):
  - `report_type`: always `health_matrix`.
  - `check_type`: the health category (`connectivity_health`, `schema_health`, `migration_health`, `config_health`, `overall_health`).
  - `provider`: provider identifier (`sqlite`, `mysql`, `postgres`, or future registered value).
  - `identifier`: subject of the check (e.g., provider name or sub-component).
  - `expected`: intended configuration/state for the category (e.g., “reachable”, “schema aligned”).
  - `actual`: detected configuration/state.
  - `status`: health vocabulary `OK` | `WARN` | `FAIL` | `N/A` (N/A indicates provider not enabled or category not applicable).
  - `severity`: frozen DBQA severity scale `INFO | WARN | ERROR | CRITICAL` shared with `drift_report.json`; status-to-severity mapping SHALL be deterministic (e.g., `OK|N/A → INFO`, `WARN → WARN`, `FAIL → ERROR` unless explicitly escalated to `CRITICAL` for gating failures).
  - `source`: origin of the signal (e.g., `runtime_check`, `drift_input`, `config`, `migration`, `orm`).
  - `hints`: array<string> (OPTIONAL) remediation notes.
  - `detected_at`: ISO-8601 timestamp (OPTIONAL).
- Aggregation guidance for `overall_health`:
  - `FAIL` if any category status is `FAIL`.
  - `WARN` if none are `FAIL` and at least one is `WARN`.
  - `OK` if all applicable categories are `OK` or `N/A`.
  - `N/A` if the provider itself is not enabled/targeted in the run.
- Output MUST be deterministic and stable for CI consumption; JSON is preferred, but any tabular projection SHALL preserve the exact field names and enumerations above.

### Log Line Projection
- Each health entry MUST be renderable as a single-line `DBQA-REPORT` log line using the same key=value schema as drift entries: `report_type=health_matrix check_type=<category> provider=<value> identifier=<value> status=<OK|WARN|FAIL|N/A> severity=<INFO|WARN|ERROR|CRITICAL> expected=<value> actual=<value> source=<value> hint=<text>`.
- Legacy status-only health lines MUST be accompanied by severity derived from the mapping above to preserve the frozen severity domain for parsers.

## 5. Integration with DBQA Pipeline
- Execution order: Health Matrix runs after NS-QA-DB-002 (Drift Detector) within the NS-QA-DB-001 pipeline, using drift outcomes as inputs where relevant.
- CI fail-fast: if any provider reports `overall_health=FAIL`, the DBQA job SHALL fail immediately and block merges.
- Consumption: downstream CI steps, dashboards, or alerts SHALL ingest the matrix output to visualize provider health; this remains a Spec-only description with no new APIs or implementations defined here.

## 6. Guardrails
- Drift semantics (types, detection, severities) remain exclusively defined by NS-QA-DB-002; this Spec MUST NOT redefine or extend drift.
- Only the health categories enumerated here are permitted; speculative or ad-hoc checks are out of scope without a Spec update.
- Health Matrix usage is limited to the DBQA pipeline; do not repurpose it for runtime monitoring or non-DBQA concerns without an approved Spec change.
- Extending the matrix (e.g., new provider or category) REQUIRES updating this Spec to document the addition while preserving the fixed output schema and vocabulary.

## ADDED Requirements
### Requirement: Provider-Matrix-Completeness
The Health Matrix MUST emit a row per configured provider (SQLite, MySQL, Postgres when enabled) with the full set of columns (`provider`, `connectivity_status`, `schema_status`, `migration_status`, `config_status`, `overall_health`) even when a provider is not enabled (reported as `N/A`).

#### Scenario: All providers enabled and healthy
- **GIVEN** SQLite and MySQL are enabled and reachable, and Postgres is enabled with matching schema/migrations/config
- **WHEN** the Multi-DB Health Matrix executes after NS-QA-DB-002
- **THEN** each provider row SHALL report `connectivity_status=OK`, `schema_status=OK`, `migration_status=OK`, `config_status=OK`, and `overall_health=OK`.

### Requirement: Fail-Fast-on-Provider-Fail
Any provider row with `overall_health=FAIL` SHALL cause the DBQA pipeline to fail-fast in CI.

#### Scenario: MySQL config misconfigured
- **GIVEN** SQLite is healthy but MySQL has an incorrect `sql_mode` yielding `config_status=FAIL`
- **WHEN** the Health Matrix runs post-drift-detection
- **THEN** the MySQL row SHALL report `overall_health=FAIL`
- **AND** the DBQA job SHALL fail immediately and block merge.

### Requirement: Warn-Aggregation-Without-Drift-Redefinition
When drift detection passes but runtime checks show partial readiness, the Health Matrix SHALL emit `WARN` without redefining drift semantics.

#### Scenario: Schema warn with migrations OK
- **GIVEN** MySQL connectivity is OK, migration history matches expected, but runtime schema verification shows minor pending alignment work (non-drift)
- **WHEN** the Health Matrix evaluates the categories
- **THEN** it SHALL set `schema_status=WARN`, `migration_status=OK`, `connectivity_status=OK`, `config_status=OK`, and aggregate `overall_health=WARN`.

### Requirement: Optional-Provider-Negotiation
Optional providers MAY be declared but not targeted in a run; the matrix SHALL mark them `N/A` while keeping columns intact.

#### Scenario: Postgres not enabled
- **GIVEN** the environment enables SQLite and MySQL only, with Postgres declared as a future provider
- **WHEN** the Health Matrix executes
- **THEN** the Postgres row SHALL appear with `connectivity_status=N/A`, `schema_status=N/A`, `migration_status=N/A`, `config_status=N/A`, and `overall_health=N/A` without affecting CI pass/fail evaluation of active providers.

### Requirement: Unified-Health-Entry-Schema
Health Matrix entries MUST populate the unified DBQA schema so the drift/health shared parser can ingest them without special-casing.

#### Scenario: Health-entry-fields-complete
- **GIVEN** a health_matrix_report is produced for MySQL
- **WHEN** the parser reads the entries
- **THEN** each entry SHALL include `report_type=health_matrix`, `check_type` for the category, `provider`, `identifier`, `expected`, `actual`, `status`, `severity` from the frozen enum, and optional `source`, `hints`, `detected_at` fields aligned with `drift_report.json`.

### Requirement: Health-Log-Line-Projection
Health Matrix output MUST emit key=value log lines that mirror the JSON schema and share the drift log-line format.

#### Scenario: Unified-health-log-lines
- **GIVEN** `health_matrix_report.json` contains status and severity per provider/category
- **WHEN** CI renders log output
- **THEN** each entry SHALL appear as `DBQA-REPORT report_type=health_matrix check_type=<category> provider=<value> identifier=<value> status=<OK|WARN|FAIL|N/A> severity=<INFO|WARN|ERROR|CRITICAL>` plus `expected`, `actual`, `source`, and repeated `hint` keys, enabling the same parser used for drift log lines.

### Requirement: Backward-Compatibility-Projection
Older health matrix outputs lacking severity MUST be projected to the unified schema before downstream consumption.

#### Scenario: Legacy-status-only-report
- **GIVEN** a legacy health matrix run emits only status columns without severity
- **WHEN** the shared parser ingests the report
- **THEN** the producer or adapter SHALL derive `severity` using the defined mapping (e.g., `FAIL → ERROR`), populate missing unified fields, and present a schema-equivalent entry set to the parser.
