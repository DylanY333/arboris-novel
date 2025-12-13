# DB Drift Detector Specification v1 (NS-QA-DB-002)

## 1. Purpose
- Define a drift detection capability that protects the NS-QA-DB-001 pipeline from silent DB changes across schema, migrations, provider/engine, and critical configuration/version surfaces.
- Provide design inputs for NS-QA-DB-002-Impl and NS-QA-DB-003 without requiring changes to DB drivers or ORM internals; implementations SHALL rely on existing reflection/metadata capabilities.
- Ensure drift findings are reported consistently (JSON + CI log lines) and enforce fail-fast behavior so drift blocks merges before runtime impact.

## 2. Drift Types and Scope
- Schema drift: table/column/index/constraint differences between declared models/metadata and live database catalogs.
- Migration drift: unapplied, out-of-order, or unknown migrations when comparing migration history (files/manifests) against the migration tracking table.
- Provider drift: database engine/vendor/cluster/instance differences versus expected configuration (e.g., MySQL vs PostgreSQL, primary vs read-only).
- Version drift: database engine version or DB driver version differing from declared supported ranges.
- Config drift: critical DB settings that alter behavior (e.g., sql_mode/ANSI settings, transaction isolation level, character set/collation) diverge from expected values.

## 3. Detection Strategies
- ORM metadata: compare model definitions (tables, columns, indexes, constraints) to detected live metadata from reflection to identify schema drift and supported provider/version expectations.
- Information schema/system catalogs: query `information_schema` (or provider equivalents) to enumerate live schema objects and critical DB settings for comparison against ORM metadata and expected configuration.
- Migration metadata: reconcile migration files/manifests with migration tracking tables to detect unapplied, missing, or unknown migrations and version ordering issues.
- Provider/version signals: obtain provider/engine and version from connection metadata and driver/package metadata; compare to declared expectations and supported ranges.
- Config signals: capture critical DB settings (e.g., isolation level, sql_mode, character set/collation) from system catalogs or session variables and compare to expected configuration profiles.

## 4. CI Integration and Behavior
- The DB Drift Detector runs within the NS-QA-DB-001 pipeline (before or alongside config/init/admin/boot/smoke) and SHALL fail-fast when any error-level drift is present.
- Drift detection MUST emit structured JSON and human-readable log lines; CI jobs SHALL archive JSON output and surface log summaries inline.
- On detection, the pipeline SHALL stop subsequent DBQA steps that depend on drifted surfaces and mark the DBQA job as failed.
- The detector SHALL operate using existing ORM reflection, migration tooling, and connection metadata APIs—no modifications to DB drivers or ORM internals are permitted.

## 5. Unified Report Schema
- `drift_report.json` MUST follow the same entry schema as `health_matrix_report.json` so a single DBQA parser can consume either report without branching logic.
- Entry fields (REQUIRED unless noted):
  - `report_type`: `drift` | `health_matrix` to disambiguate producers.
  - `check_type`: string describing the drift category (`schema`, `migration`, `provider`, `version`, `config`, `permission` when applicable) or the health category defined in `openspec/specs/qa/multi_db_health_matrix_spec.md`.
  - `provider`: provider identifier (`sqlite`, `mysql`, `postgres`, etc.); REQUIRED for `health_matrix` entries and OPTIONAL for `drift` entries when the drift is provider-specific.
  - `identifier`: string pinpointing the drifted surface or health subject (e.g., DB name, table/column/index, migration version, config key, provider row).
  - `expected`: string or structured value expressing the intended configuration/state.
  - `actual`: string or structured value expressing the detected configuration/state.
  - `status`: string using the health vocabulary `OK` | `WARN` | `FAIL` | `N/A` when applicable; drift entries MAY omit `status` but SHALL remain compatible for parsers that expect the field.
  - `severity`: string constrained to the frozen severity scale `INFO | WARN | ERROR | CRITICAL`; no other values are permitted across any DBQA report.
  - `source`: string describing where the signal originated (e.g., `orm`, `information_schema`, `migration`, `config`, `runtime_check`).
  - `hints`: array<string> (OPTIONAL) capturing remediation guidance such as `run migration X`, `update env var Y`, `check role Z`.
  - `detected_at`: ISO-8601 timestamp (OPTIONAL) marking when the entry was produced.
- Top-level metadata MAY include `detector_version`, `target_provider`, or run identifiers, but SHALL NOT alter the entry schema.
- Backward compatibility: older health matrix reports that only emitted status columns MUST be projected into this schema (including `severity`) before downstream consumption.
- Integration contract: `drift_report.json` entries MUST remain schema-compatible with `health_matrix_report.json` entries defined in `openspec/specs/qa/multi_db_health_matrix_spec.md`; field names, severity domain, and allowed values SHALL stay aligned.

### Log Line Projection
- Each entry (drift or health) MUST be renderable as single-line `DBQA-REPORT` log lines for CI readability; the legacy `DB-DRIFT` prefix remains permitted for drift entries as long as the field set is identical.
- Log line schema: `report_type=<drift|health_matrix> check_type=<value> provider=<value> identifier=<value> status=<OK|WARN|FAIL|N/A> severity=<INFO|WARN|ERROR|CRITICAL> expected=<value> actual=<value> source=<value> hint=<text>` where repeated `hint` keys represent multiple hints.
- Log lines are a 1:1 projection of JSON entries; no additional ambiguous keys are allowed, and field semantics MUST remain identical to the unified JSON schema.

## ADDED Requirements
### Requirement: Drift-Report-Schema-Match
Every drift_report entry MUST include the unified report fields so downstream consumers can treat drift and health entries identically.

#### Scenario: Required-fields-enforced
- GIVEN the Drift Detector produces a `drift_report.json`
- WHEN a DBQA consumer parses the report
- THEN every entry SHALL include `report_type=drift`, `check_type`, `identifier`, `expected`, `actual`, and `severity` from the frozen enum, plus optional `provider`, `status`, `source`, `hints`, and `detected_at`; missing required fields MUST cause the entry to be treated as invalid.

### Requirement: Unified-Parser-Compatibility
The Drift Detector output MUST be consumable by the same parser that reads the Multi-DB Health Matrix report without schema branching.

#### Scenario: Single-parser-consumption
- GIVEN a unified DBQA report parser
- WHEN it receives either a `drift_report.json` or a `health_matrix_report`
- THEN it SHALL parse both using the shared schema (`report_type`, `check_type`, `provider`, `identifier`, `expected`, `actual`, `status` when present, `severity`, `hints`) without branching logic or duplicate implementations.

### Requirement: Log-Line-Projection
Drift findings MUST produce human-readable log lines that faithfully mirror the JSON schema.

#### Scenario: Key-value-log-lines
- GIVEN `drift_report.json` entries with severity and hints
- WHEN a human-readable log is generated
- THEN each drift SHALL produce key=value `DBQA-REPORT` (or `DB-DRIFT`) log_line(s) whose fields correspond 1:1 to the JSON schema with `report_type`, `check_type`, `identifier`, `expected`, `actual`, `status` when present, `severity`, `source`, and repeated `hint` keys for multiple hints.

### Requirement: Severity-Scale-Frozen
The severity scale for all DBQA reports SHALL remain `INFO | WARN | ERROR | CRITICAL` and MUST be shared between drift and health matrix outputs.

#### Scenario: Severity-domain-rejected
- GIVEN a producer attempts to emit `severity=NOTICE` in `drift_report.json`
- WHEN the report is validated by the shared parser
- THEN the entry SHALL be rejected as invalid because severity is not in `INFO | WARN | ERROR | CRITICAL`, and the producer MUST emit a compliant severity value instead.

### Requirement: Schema-Drift-Detection
#### Scenario:
- GIVEN ORM metadata declares a table/column/index/constraint that is missing or altered in the live information_schema/system catalog
- WHEN the DB Drift Detector compares ORM metadata to system catalogs
- THEN it SHALL emit a schema drift item with `drift_type=schema`, `identifier` pinpointing the table/column/index/constraint, `expected` vs `actual` values, `severity=ERROR`, and `hints` describing reconciliation actions (e.g., run migration or update model).

### Requirement: Migration-Drift-Detection
#### Scenario:
- GIVEN a migration manifest/file set includes version `Vx` and the migration tracking table shows `Vx` unapplied or an unknown migration `Vy` applied
- WHEN the DB Drift Detector reconciles migration metadata with the tracking table
- THEN it SHALL emit migration drift items detailing unapplied, out-of-order, or unknown migrations with identifiers tied to migration versions, expected ordering, actual state, severity, and hints to apply/rollback/fix the migration history.

### Requirement: Provider-Version-Drift-Detection
#### Scenario:
- GIVEN the expected provider/version profile is `mysql 8.x` with a specific driver version range and the live connection reports `postgres 14.x` or a driver outside the supported range
- WHEN the DB Drift Detector inspects provider/engine metadata and driver/package versions
- THEN it SHALL emit provider/version drift items showing expected vs actual provider/version, mark severity=ERROR, and include hints to align environment/config to the supported provider/version profile.

### Requirement: Config-Drift-Detection
#### Scenario:
- GIVEN critical DB settings (e.g., sql_mode, transaction isolation, character set/collation) are specified in the expected configuration profile
- WHEN the DB Drift Detector reads configuration values from system catalogs/session variables and compares them to expectations
- THEN it SHALL emit config drift items for any mismatch with expected vs actual values, severity, and hints to adjust DB/session configuration without altering drivers or ORM internals.

### Requirement: DBQA-Drift-Failfast-Reporting
#### Scenario:
- GIVEN the NS-QA-DB-001 pipeline runs the DB Drift Detector before dependent DBQA stages
- WHEN any drift item with severity=ERROR is produced
- THEN the pipeline SHALL fail-fast, emit both JSON and log-line outputs containing `drift_type`, `identifier`, `expected`, `actual`, `severity`, `hints`, archive the JSON as a CI artifact, and block downstream DBQA execution.
