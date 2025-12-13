# Backend Test Harness & PYTHONPATH Spec v1 (NS-SYS-007)

## 1. Purpose and Scope
- Define a single backend pytest startup profile (working directory, PYTHONPATH, commands) that matches local development, CI, and editor-integrated runners.
- Document the backend test directory layout (`backend/tests`) and how conftest fixtures are loaded without altering any business logic or test semantics.
- Clarify environment prerequisites (Python version, env var shape, optional .env.test) and how they are surfaced in automated pipelines.

## 2. Standard Layout and Entry Points
- Working directory for all invocations SHALL be the repository root to honor `pytest.ini` and relative resource paths.
- Tests live under `backend/tests`, mirroring `backend/app` modules; shared fixtures/conftest live in `backend/tests/conftest.py`.
- Default module import path is `backend/app` via `PYTHONPATH` (in `pytest.ini`) to keep imports consistent across runners.

## 3. Startup Commands and Environment
- Canonical startup command for all backend test runs (local shell, CI jobs, IDE runners) SHALL be `PYTHONPATH=backend/app pytest backend/tests` executed from the repository root; targeted runs MAY append standard pytest selectors/flags but MUST preserve this cwd and PYTHONPATH pairing.
- Dependencies are installed from `backend/requirements.txt` plus `backend/requirements-dev.txt`; Python 3.11 is the reference version (aligned with CI).
- Environment variables for DB-backed tests use `DB_PROVIDER` and `DATABASE_URL` (or MySQL-specific vars). Local runs MAY load them from a `.env.test` or shell exports; values MUST mirror CI matrices when comparing results.

## 4. CI Alignment
- GitHub Actions workflow `.github/workflows/dbqa.yml` runs on Ubuntu with Python 3.11, sets `PYTHONPATH=backend/app`, installs both requirements files, and executes the canonical repo-root command form (`PYTHONPATH=backend/app pytest …`), using `--no-cov` for the targeted health matrix check before running the full suite.
- CI matrix configures SQLite in-memory and MySQL-mocked modes via `GITHUB_ENV`; local replicas SHALL reuse the same variable names to avoid divergent fixture behavior.
- CI working directory remains repo root; coverage flags may be added by future jobs but MUST preserve the same PYTHONPATH and testpaths.

## 5. Tooling and Editor Integration
- VS Code/PyCharm or other test runners MUST set working directory to repo root and ensure `PYTHONPATH=backend/app`, invoking the canonical `PYTHONPATH=backend/app pytest backend/tests` form (plus optional selectors) so discovery matches CLI/CI.
- Test discovery SHOULD target `backend/tests` and respect `python_files = test_*.py` from `pytest.ini`; custom runner filters SHALL not bypass conftest loading.
- Any new tooling wrapper (make targets, scripts) SHALL delegate to the canonical command and avoid hard-coding absolute paths so cross-platform users can run identically.

## ADDED Requirements

### Requirement: Local-Backend-Pytest-Startup
Local developers SHALL run backend tests from the repository root with PYTHONPATH pointing to `backend/app` so imports, fixtures, and relative paths match the shared harness.

#### Scenario: Developer runs full backend suite
- **WHEN** a developer executes `PYTHONPATH=backend/app pytest backend/tests` at repo root after installing `backend/requirements(-dev).txt`
- **THEN** pytest SHALL discover tests under `backend/tests`, load `conftest.py`, and resolve imports identically to CI.

### Requirement: CI-Backend-Harness-Parity
CI pipelines SHALL execute backend tests from repo root with `PYTHONPATH=backend/app`, Python 3.11, and the same dependency set as local dev, differing only by matrix-specific environment variables.

#### Scenario: DB QA workflow runs
- **GIVEN** the GitHub Actions matrix sets SQLite and MySQL-mocked environments
- **WHEN** the workflow runs `pytest --no-cov backend/tests/test_db_health_matrix.py -q` and `pytest backend/tests -q` with `PYTHONPATH=backend/app`
- **THEN** test discovery/import paths SHALL mirror local runs, and environment-driven branches SHALL reflect the matrix values only.

### Requirement: Editor-and-Third-Party-Runner-Alignment
IDE or third-party test runners (e.g., VS Code Test Explorer) MUST configure working directory = repo root and inject `PYTHONPATH=backend/app` to reuse pytest.ini discovery rules and fixtures.

#### Scenario: VS Code debugger executes a single test
- **WHEN** a developer runs `test_chapter_context_service.py` via VS Code with cwd set to repo root and PYTHONPATH set to `backend/app`
- **THEN** pytest SHALL honor `python_files = test_*.py`, load `backend/tests/conftest.py`, and import backend modules without path errors, matching CLI/CI behavior.
