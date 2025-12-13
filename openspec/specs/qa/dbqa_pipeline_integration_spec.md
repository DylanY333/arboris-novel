# DB QA Pipeline Integration Specification v1 (NS-QA-DB-001-D)

## 1. Purpose
- Define a single DB QA pipeline that threads config → init → admin → boot → smoke → CI, replacing scattered per-file execution with an ordered, fail-fast flow.
- Ensure existing tests remain the authoritative contract for DB URL composition, MySQL init/admin handling, and app boot smoke coverage.
- Document CI orchestration, coverage gates, and artifact expectations so DB changes cannot merge without passing the unified pipeline.

## 2. Pipeline Scope and Order
- Stages: `config` (settings assembly) → `init` (app-user DB existence) → `admin` (admin-assisted creation paths) → `boot` (service startup pre-checks) → `smoke` (FastAPI health) → `CI` (reporting and matrix wiring).
- Execution is ordered and fail-fast: a failure in any stage blocks downstream stages and marks the DBQA job red.
- Stage-to-test mapping:
  - `config`: `backend/tests/test_config_db_url.py`
  - `init`: `backend/tests/test_db_init_mysql.py` (app user flows)
  - `admin`: `backend/tests/test_db_admin_edge_cases.py`
  - `boot` + `smoke`: `backend/tests/test_smoke_app.py`
- Coverage gate: `pytest.ini` enforces `--cov=app.db --cov-report=term-missing --cov-fail-under=85`; DBQA runs must honor this gate.

## 3. Tooling and Execution Profile
- Test runner: `pytest` with default `testpaths=backend/tests`, `pythonpath=backend/app`.
- Markers: `dbqa` marker is available for future grouping; current DBQA files run via explicit test selection.
- Logging: failures must surface full assertion messages; CI artifacts collect pytest output and coverage reports.

## 4. Workflow Integration (CI)
- Trigger: PRs or commits touching `backend/app/core/config.py`, `backend/app/db/init_db.py`, `backend/tests/test_config_db_url.py`, `backend/tests/test_db_init_mysql.py`, `backend/tests/test_db_admin_edge_cases.py`, or `backend/tests/test_smoke_app.py` MUST run the DBQA job; other PRs MAY opt-in.
- Command shape: `pytest backend/tests/test_config_db_url.py backend/tests/test_db_init_mysql.py backend/tests/test_db_admin_edge_cases.py backend/tests/test_smoke_app.py -q` (inherits global addopts, including coverage gate).
- Artifacts: publish pytest results (junit or raw logs) and coverage output; retain logs for config/init/admin stages to debug fail-fast exits.
- Matrix note (NS-QA-DB-001-C): DBQA job participates in the CI matrix and must block merges on failure or coverage regression.

## Builder Summary
- Run DB QA as a single ordered pipeline (config → init → admin → boot → smoke) with fail-fast semantics.
- Keep DB URL composition, MySQL init/admin handling, and SQLite smoke expectations locked to existing pytest suites.
- Enforce coverage gate from `pytest.ini` and surface CI artifacts/logs so DB changes cannot merge without passing the pipeline.
- Wire CI triggers to relevant DB code/test changes and ensure the DBQA matrix job blocks merges.

## ADDED Requirements
### Requirement: DBQA-Pipeline-Ordered-Failfast
The DB QA pipeline MUST execute stages in the order config → init → admin → boot → smoke, stopping immediately on the first failure and marking the DBQA job as failed.

#### Scenario: Stage ordering enforced
- **WHEN** the DBQA job runs in CI or locally
- **THEN** it SHALL invoke tests in the declared order (`test_config_db_url.py` → `test_db_init_mysql.py` → `test_db_admin_edge_cases.py` → `test_smoke_app.py`)
- **AND** any failure in an earlier stage SHALL prevent later stages from running and fail the job.

### Requirement: DBQA-Config-Coverage
DB configuration behavior (DB provider selection, URL composition, fallback normalization, and missing-field errors) MUST remain deterministic and covered by the pipeline’s coverage gate.

#### Scenario: Config stage executes with coverage gate
- **WHEN** the config stage runs `backend/tests/test_config_db_url.py` under pytest
- **THEN** it SHALL validate MySQL composition, SQLite composition, DATABASE_URL fallback/normalization, and missing MySQL fields
- **AND** the run SHALL honor `pytest.ini` coverage settings (`--cov=app.db --cov-fail-under=85`), failing the stage if coverage drops below the threshold.

### Requirement: DBQA-Init-Admin-Error-Handling
Database initialization MUST differentiate authentication failures (1045), missing database errors (1049), and admin creation flows, including admin credential failure/privilege issues, without silent fallbacks.

#### Scenario: Init/admin stages validate error handling
- **WHEN** the pipeline runs `backend/tests/test_db_init_mysql.py` and `backend/tests/test_db_admin_edge_cases.py`
- **THEN** it SHALL confirm `_ensure_database_exists` verifies the app user first, fails cleanly on 1045, requests admin creds on 1049, uses admin creds to create the DB when provided, and fail-fast on admin auth/privilege errors while disposing connections.

### Requirement: DBQA-Boot-Smoke-Guardrail
Application boot in SQLite mode MUST be smoke-tested to ensure service startup and health probing succeed with DB provider set to SQLite.

#### Scenario: Smoke stage validates FastAPI health
- **WHEN** `backend/tests/test_smoke_app.py` runs with `DB_PROVIDER=sqlite` and an in-memory `DATABASE_URL`
- **THEN** the app SHALL start without crashing, `/api/health` SHALL return HTTP 200 with `status=healthy`, `app` matching settings, and `version` matching the FastAPI app metadata.

### Requirement: DBQA-CI-Integration-and-Reporting
The DBQA pipeline MUST be integrated into the CI matrix (NS-QA-DB-001-C), triggered on DB-related changes, and produce artifacts that show stage-level logs and coverage status.

#### Scenario: CI job blocks merge on DBQA failure
- **WHEN** a PR touches DB config/init/admin code or DBQA tests
- **THEN** the CI job SHALL run the DBQA command, collect pytest logs and coverage reports as artifacts, and block merge if any stage fails or coverage falls below `--cov-fail-under=85`.
