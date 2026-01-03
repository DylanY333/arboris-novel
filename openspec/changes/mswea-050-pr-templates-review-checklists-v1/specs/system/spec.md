## ADDED Requirements

### Requirement: MSWEA-PR-Body-Structure
All MSWEA PRs (especially ci/finalized -> main merge batches) MUST include sections for Title, Context, Scope (Allowed/Forbidden), Proposed Changes, Evidence, Risk & Rollback, and Governance.

#### Scenario: Minimal compliant PR body
- **GIVEN** a PR/merge batch is proposed
- **WHEN** the PR body is written
- **THEN** it MUST contain all required sections and include one evidence command.

### Requirement: MSWEA-Evidence-Format
Evidence MUST be provided as script-only stdout from a single command (or a small fixed list when explicitly stated).

#### Scenario: Evidence is rerunnable
- **GIVEN** a PR requires evidence
- **WHEN** evidence is provided
- **THEN** it MUST be a rerunnable command with stdout reference, not narrative text.

### Requirement: MSWEA-Branch-Role-Semantics
PR documentation MUST respect branch roles: task/* for candidate work, ci/finalized for CI-only finalize source, and main for stable release. Humans MUST NOT push finalize commits to ci/finalized.

#### Scenario: Branch roles are explicit
- **GIVEN** a PR/merge batch is documented
- **WHEN** the branch roles are described
- **THEN** it MUST state task/* as candidate, ci/finalized as CI-only finalize, and main as stable release.

### Requirement: MSWEA-Review-Checklist
A review checklist MUST be used and MUST cover forbidden paths, evidence commands, artifacts commit status, and governance rules for DONE/CI finalize and dual-branch model.

#### Scenario: Reviewer verification
- **GIVEN** a reviewer receives a PR/merge batch
- **WHEN** they inspect the checklist
- **THEN** it MUST allow mechanical PASS/FAIL decisions for required governance checks.
