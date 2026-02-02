# Wave2 Optimization Playbook SSOT v1

## 1) Definitions
- Optimization scope includes performance, maintainability, complexity reduction, dependency health, and architecture adjustments.
- Optimization is not feature work; new user-facing behavior belongs to feature tasks.

## 2) Allowed Optimization Triggers
- Failure receipts analysis (W2-09) indicating recurring failure categories or hotspots.
- CI metrics / performance baseline regressions (future pipeline signals).
- Dedicated Optimization taskcard (Task type=Optimization) with clear scope.

Forbidden triggers:
- Opportunistic refactors during feature delivery.
- "Feels better" changes without evidence.

## 3) Safe Refactor Patterns
- Pure renaming (no behavior change) with all gates passing.
- Small, localized function extraction (single file/module) with all gates passing.
- Dead code removal with proven no references and all gates passing.
- Performance optimizations with before/after metrics or proxy measurements.

## 4) Forbidden Refactors
- Cross-module migration unless explicitly scoped as a migration task.
- Public API changes unless explicitly scoped as a compatibility task.
- Data model / DB schema changes unless explicitly scoped as a migration task.
- Security/authentication logic changes unless explicitly scoped as a security task.

## 5) Required Gates & Evidence
- Gates must run in order: `g0 -> g3` via `bash scripts/dev/wave2_gates.sh g{0..3}`.
- Evidence Pack must include stdout/stderr, exit codes, diffs, and failure receipts on failure.
- Optimization-specific evidence must include:
  - "what changed" summary
  - "why safe" justification
  - impact scope (files touched)

## 6) Preapprove Alignment
- Optimization commands must be within the preapprove allowlist.
- Any required command outside the allowlist requires human approval or a dedicated allowlist extension task.

## 7) Failure Handling (W2-06/W2-09)
- Any optimization failure MUST emit a failure receipt (W2-09).
- failure_code must map to W2-06 taxonomy.

## 8) WAIT / Reset Clause
WAIT must be declared when any of the following occur:
- Gates show instability or non-deterministic results.
- Scope expansion or drift risk is identified.
- Performance impact cannot be verified or measured.

When WAIT is declared:
- Pause optimization work immediately.
- Return to this playbook for revision or split into smaller tasks.
