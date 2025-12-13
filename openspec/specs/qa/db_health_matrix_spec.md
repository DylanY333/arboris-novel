# DB Health Matrix Specification v1 (NS-QA-DB-003)

## 1. Purpose
- Define a provider-agnostic health matrix that reports DB connectivity, schema alignment, migration versioning, and critical configuration health for each supported provider in the NS-QA-DB-001 pipeline.
- Align with NS-QA-DB-002 (Drift Detector) by consuming its results without redefining drift semantics and by sharing a unified report schema and severity scale for downstream parsers.
- Provide a consistent output schema for CI dashboards, reports, and alerts to evaluate DB readiness across SQLite, MySQL, and future providers without changing drivers/ORM code.

## 2. Scope and Provider Matrix
- Providers covered: SQLite, MySQL, and optional Postgres as a template for future provider onboarding.
- The matrix treats each provider as a row entry with fixed health columns (`provider`, `connectivity_status`, `schema_status`, `migration_status`, `config_status`, `overall_health`).
- Adding a provider SHALL reuse the same column set and status vocabulary; doing so requires a Spec update that documents provider-specific considerations without altering NS-QA-DB-002 drift definitions.
- Providers MAY be marked N/A when not enabled in the environment; the matrix SHALL still emit the full column set for consistency.

## 3. Health Categories
- `connectivity_health`: ability to establish a connection, basic latency/timeout expectations, and authentication reachability. It reports only current connectivity state and does not infer drift.
- `schema_health`: whether the live schema matches the expected versioned definition at runtime. Drift semantics remain owned by NS-QA-DB-002; this category reports current conformance (e.g., synced, partial, unknown).
- `migration_health`: alignment of applied migration version markers with the expected migration plan (e.g., head version present, no pending/unknown migrations). Does not redefine migration drift.
- `config_health`: critical DB settings health (e.g., charset/collation, pool size, isolation level, sql_mode) against the expected profile for the provider. Reports present-state health only.
- Category boundaries: drift detection is handled upstream by NS-QA-DB-002; this matrix consumes those findings (or their absence) to set statuses but does not introduce new drift types.

## 4. Health Matrix Output Schema
- Per provider fields (all REQUIRED):
  - `provider`: provider identifier (`sqlite`, `mysql`, `postgres`, or future registered value).
  - `connectivity_status`
  - `schema_status`
  - `migration_status`
  - `config_status`
  - `overall_health`
- Status vocabulary for category fields: `OK` | `WARN` | `FAIL` | `N/A` (N/A indicates provider not enabled or category not applicable).
- Aggregation guidance for `overall_health`:
  - `FAIL` if any category status is `FAIL`.
  - `WARN` if none are `FAIL` and at least one is `WARN`.
  - `OK` if all applicable categories are `OK` or `N/A`.
  - `N/A` if the provider itself is not enabled/targeted in the run.
- Output MUST be deterministic and stable for CI consumption; format MAY be JSON or table, but field names and values SHALL match the schema above.

## 5. Unified Report Schema & Severity
- `health_matrix_report` entries MUST be consumable by the same parser that reads `drift_report.json` as defined in `openspec/specs/qa/db_drift_detector_spec.md`.
- Normalized entry schema (compatible with `drift_report`):
  - `check_type` (alias of `drift_type`): string constrained to health categories (`connectivity`, `schema`, `migration`, `config`, `provider_health` when aggregating).
  - `identifier`: provider or check target (e.g., `mysql`, `postgres`, `sqlite`).
  - `expected`: expected status value for the check (typically `OK` or `N/A` when the provider is disabled).
  - `actual`: observed status (`OK`, `WARN`, `FAIL`, `N/A`) as produced by the matrix.
  - `severity`: unified severity scale value `INFO | WARN | ERROR | CRITICAL`, derived deterministically from `actual` (e.g., `OK`/`N/A`→`INFO`, `WARN`→`WARN`, `FAIL`→`CRITICAL` unless a Spec-defined mapping downgrades to `ERROR` for non-blocking cases).
  - `hints`: array<string> (OPTIONAL) suggesting remediation (e.g., rerun migrations, fix credentials, align sql_mode).
- Unified severity scale semantics:
  - `INFO`: informational or passing state; no action required.
  - `WARN`: attention recommended; action soon but not blocking CI unless policy elevates it.
  - `ERROR`: actionable deviation that should block progression in most environments but not necessarily an outage-level issue.
  - `CRITICAL`: immediate action required; MUST fail-fast in CI and block merges.
- Contract: Health Matrix consumers MUST be able to read both `health_matrix_report` and `drift_report.json` via a single unified parser implementation using the shared schema above; no component may introduce alternate severity labels or field names for these reports.

## ADDED Requirements
### Requirement: Unified-Severity-Scale
The Health Matrix MUST share the same severity vocabulary as the Drift Detector.

#### Scenario: Severity-normalization
- GIVEN any DBQA component (drift or health) emits a report entry
- WHEN it sets `severity`
- THEN the value MUST be one of `INFO`, `WARN`, `ERROR`, or `CRITICAL`; any other value MUST be rejected or explicitly mapped per Spec-defined rules.

### Requirement: Health-Matrix-Compatible-Parser
Health Matrix outputs MUST be parseable by the same implementation that parses drift reports.

#### Scenario: Parser-reuse
- GIVEN a unified DBQA report parser
- WHEN it receives a `health_matrix_report` entry
- THEN it SHALL map `check_type` to `drift_type`, keep `identifier`, `expected`, `actual`, `severity`, `hints` aligned, and parse it without separate logic paths from `drift_report.json`.

### Requirement: Backwards-Compatibility-Health-Matrix
Existing Health Matrix behavior MUST remain semantically intact while supporting the unified schema.

#### Scenario: Status-to-severity-mapping
- GIVEN existing Health Matrix checks that already output `OK`, `WARN`, `FAIL`, `N/A`
- WHEN this Spec Delta is applied
- THEN those outputs SHALL map to the unified schema without changing their meaning (e.g., `OK`/`N/A`→`INFO`, `WARN`→`WARN`, `FAIL`→`CRITICAL` unless explicitly downgraded to `ERROR` for non-blocking cases), and consumers SHALL continue to interpret statuses consistently.
