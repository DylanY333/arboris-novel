# Unified Coverage Gate & pytest.ini Spec v1 (NS-QA-CORE-001)

## 1. Purpose and Scope
- Establish a unified coverage gate for backend (and any future frontend Python components) that aligns pytest, pytest-cov, and CI behavior without changing application code.
- Define include/exclude coverage targets, default thresholds, and how thresholds evolve over time.
- Provide exemplar `pytest.ini` coverage options and CI invocation guidance so local and automated runs produce consistent coverage outcomes.

## 2. Coverage Targets and Exclusions
- Primary include targets: `backend/app/**` and other backend Python packages under `backend/` that ship to production (e.g., `backend/db` helpers).
- Tests themselves (`backend/tests/**`), generated artifacts, migrations, and temporary fixtures SHALL be excluded from coverage impact.
- Frontend JS/TS coverage is out of scope for this spec version; adding it REQUIRES a future Spec update.

## 3. Thresholds and Evolution Strategy
- Baseline coverage gate is `85%` (aligned with current `pytest.ini` `--cov-fail-under=85`); raises SHALL occur incrementally (e.g., +2–5%) with explicit Spec updates.
- Teams MAY pilot higher thresholds locally via overrides but SHALL not raise CI gates without updating this Spec and communicating the new target.
- Coverage gates apply equally to local and CI runs; temporary reductions MUST be justified and codified via a Spec change.

## 4. Pytest Configuration (Exemplar)
- `pytest.ini` SHOULD set:  
  `[pytest]`  
  `addopts = --cov=backend/app --cov-report=term-missing --cov-fail-under=85`  
  `testpaths = backend/tests`  
  `pythonpath = backend/app`  
  Additional `--cov` entries MAY include other backend packages (e.g., `backend/db`) without adding tests to coverage accounting.
- XML/HTML reports MAY be emitted in CI (`--cov-report=xml:coverage.xml --cov-report=term`) for upload; local runs MAY omit XML to stay fast.

## 5. CI Workflow Alignment
- CI jobs SHALL invoke pytest with the same coverage flags as `pytest.ini`, ensuring `PYTHONPATH=backend/app` and running from repo root.
- Coverage artifacts (e.g., `coverage.xml`) MAY be uploaded for reporting, but pass/fail MUST hinge on `--cov-fail-under` using the baseline threshold unless a Spec-approved higher gate is in effect.
- Matrixed CI runs (e.g., DB providers) SHALL each enforce the gate; aggregated reporting MUST not mask a failing matrix leg.

## ADDED Requirements

### Requirement: CI-Coverage-Enforcement
CI SHALL run backend pytest with coverage flags matching `pytest.ini` and fail the job when coverage drops below the baseline threshold.

#### Scenario: CI enforces 85 percent
- **GIVEN** `--cov=backend/app --cov-report=term-missing --cov-fail-under=85` is configured
- **WHEN** the CI job runs `pytest backend/tests` from repo root with `PYTHONPATH=backend/app`
- **THEN** the job SHALL fail if effective coverage is <85% and succeed otherwise, uploading reports if configured.

### Requirement: Local-Developer-Full-Coverage-Run
Developers SHALL be able to reproduce CI coverage locally using the same working directory, PYTHONPATH, and coverage flags.

#### Scenario: Developer verifies coverage before push
- **WHEN** a developer runs `PYTHONPATH=backend/app pytest backend/tests --cov=backend/app --cov-report=term-missing --cov-fail-under=85`
- **THEN** the command SHALL measure only production packages (excluding tests/migrations), emit a terminal report, and match the CI gate outcome.

### Requirement: Excluded-Modules-Do-Not-Block
Excluded paths (tests, migrations, generated assets) MUST NOT affect coverage calculations or gating results.

#### Scenario: Migration scripts ignored
- **GIVEN** migration helpers under `backend/db/migrations` are marked excluded in coverage config
- **WHEN** pytest with coverage runs
- **THEN** uncovered migration lines SHALL not reduce the reported coverage percentage nor trigger gate failures.

### Requirement: Threshold-Evolution-Control
Coverage threshold increases MUST be deliberate, announced via Spec updates, and applied uniformly across local and CI runs.

#### Scenario: Raising gate to 88 percent
- **WHEN** the team agrees to raise the gate from 85% to 88% and updates this Spec plus `pytest.ini` accordingly
- **THEN** both local and CI invocations SHALL enforce 88% via `--cov-fail-under=88`, and any temporary downgrade would require another Spec change.

## Appendix: Delta — Frontend Coverage Gate (NS-QA-CORE-001-Delta-FE)
- Spec-only governance delta; no CI/workflow/runner changes are introduced here. Implementation SHALL be tracked separately (e.g., NS-QA-CORE-001-Impl-FE).

### Frontend Coverage Target
- Scope: production-facing frontend source under `frontend/src/**`; tests and mocks live under `frontend/tests/**` or `frontend/src/**/__tests__/**` and do not count toward coverage numerators.
- Measurement: line coverage SHALL be the enforced metric; branch/function/statement MAY be reported but are non-gating unless this Spec is further updated.
- Tooling reference: Vitest coverage using V8/c8 provider (per `frontend/vitest.config.ts`) SHALL be the reference implementation; alternative JS/TS coverage tooling MAY be piloted locally but SHALL not diverge in scope or thresholds without a Spec change.
- Inputs/outputs: coverage is produced by frontend unit/integration test runs (e.g., `vitest --coverage`) and emits reports (HTML/LCOV/JSON) under `frontend/coverage/**` or the tool default; gating decisions SHALL consume these reports without altering CI scripts in this Delta.

### Threshold & Gate Policy
- Frontend gate threshold: `80%` line coverage on the scoped `frontend/src/**` set.
- Gate shape: layered gates — the existing backend gate (NS-QA-CORE-001) remains frozen at its current semantics/thresholds; the frontend gate is an additional, independent check.
- Unified governance: the unified coverage gate is satisfied only when BOTH backend and frontend gates pass; no weighted averaging or dilution of the backend requirement is permitted.
- Fail policy (Spec-only): PR/CI SHALL fail when frontend coverage falls below 80% once the gate is implemented; temporary waivers or reductions REQUIRE a Spec delta and review.

### Exclusions & Ignore Policy
- Allowed exclusions (auditable allowlist):
  - Generated or build outputs: `frontend/dist/**`, `frontend/public/**`.
  - Type-only and environment definitions: `frontend/env.d.ts`, `frontend/src/**/*.d.ts`.
  - UI story/demo artifacts: `frontend/src/**/stories/**` and `frontend/src/**/*.stories.@(ts|tsx|js|jsx)`.
  - Test scaffolding: `frontend/tests/**`, `frontend/src/**/__tests__/**`, `frontend/src/**/__mocks__/**`, `frontend/src/**/test_utils/**`.
- Governance: any new exclusion MUST be proposed via a Spec Delta and review; modifying CI/runner ignore flags to widen exclusions without Spec approval is prohibited.

### Relationship to Backend Coverage Gate (NS-QA-CORE-001)
- Backend gate remains unchanged and frozen; this Delta does not alter its thresholds, tooling, or enforcement semantics.
- Frontend gate participates in the unified QA coverage governance as a sibling layer (frontend + backend) on the same QA gate checklist/reporting surface.
- The introduction of the frontend gate SHALL NOT be used to justify relaxing or bypassing the backend gate.

### Implementation Notes (Out of Scope)
- CI workflow updates, Vitest/Jest runner flag changes, and enforcement wiring are OUT OF SCOPE here and SHALL be delivered via a dedicated implementation task (e.g., NS-QA-CORE-001-Impl-FE).
- This Delta is limited to governance, targets, thresholds, and exclusion policy definitions only.

## Delta — Frontend Coverage Inclusion (Governance, Spec-only)
- Governance: frontend coverage scope/threshold/exclusions are defined here for visibility; CI behavior MUST remain unchanged until a future explicit enablement implementation task lands. Backend coverage gate remains the ONLY enforced gate today.
- Scope (spec-level target): include `frontend/src/**` as the canonical frontend source root. If tests exist under `frontend/tests/**` or colocated `__tests__`/`__mocks__` folders, they MAY produce coverage reports but SHALL NOT trigger enforcement until the gate is enabled.
- Threshold (target, non-enforced): target frontend line coverage is frozen at `80%` for `frontend/src/**` only. Backend threshold and enforcement are unchanged by this Delta.
- Exclusions (bounded list): `frontend/src/generated/**`, `frontend/src/**/__mocks__/**`, `frontend/src/**/fixtures/**`, `frontend/tests/**`, `frontend/dist/**` and other build artifacts, and any `vendor/third_party/**` assets SHALL be excluded from frontend coverage calculations. Exclusions MUST NOT be expanded without a future Spec Delta.
- Relationship model: backend and frontend coverage SHALL be governed as independent gates; the recommended model is sibling gates (no averaging). When the frontend gate is later enabled, a frontend coverage miss MUST fail the relevant frontend coverage job and, by policy, fail the overall CI pipeline. Until then, frontend coverage MUST NOT cause CI failure.
- Enablement: wiring coverage tooling, CI jobs, or thresholds for frontend enforcement is explicitly out of scope; it REQUIRES a separate implementation task and CI updates.

### Requirements (Delta)

#### Requirement: FE-Not-Enforced-Today
- **GIVEN** CI currently enforces only the backend coverage gate (NS-QA-CORE-001)
- **WHEN** frontend tests run and emit coverage reports
- **THEN** CI MUST NOT fail due to frontend coverage results because the frontend gate is not enabled.

#### Requirement: FE-Governance-Only
- **GIVEN** this Delta defines the frontend scope, threshold, and exclusions
- **WHEN** the frontend gate remains disabled
- **THEN** the frontend target acts as governance-only guidance with no CI enforcement.

#### Requirement: FE-Future-Pass-Fail
- **GIVEN** a future implementation enables the frontend coverage gate with the frozen `80%` target
- **WHEN** measured frontend coverage is below `80%`
- **THEN** the frontend coverage job MUST fail and the CI pipeline MUST fail accordingly
- **AND WHEN** measured frontend coverage is at or above `80%`
- **THEN** the frontend gate passes and CI MAY proceed, subject to backend gate results.

#### Requirement: FE-Exclusions-Bounded
- **GIVEN** frontend coverage is computed
- **WHEN** files match the bounded exclusion list (generated code, third_party/vendor assets, mocks/fixtures, build artifacts, dedicated test folders)
- **THEN** they MUST be excluded from coverage calculation
- **AND** exclusion scope MUST NOT expand without a new Spec Delta.
