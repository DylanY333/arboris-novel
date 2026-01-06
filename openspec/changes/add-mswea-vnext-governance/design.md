## Context
MSWEA requires a unified, top-down governance layer so autonomous execution can run unattended without losing determinism or evidence. This change defines standards and contracts only; implementation follows after approval.

## Goals / Non-Goals
- Goals:
  - Define the SSOT for runner evidence execution, preflight gating, blocked taxonomy, and assumption handling.
  - Establish a guard manifest and policy promotion workflow to control guard sprawl and evolution.
  - Provide a phased P3-P5 blueprint and task map.
- Non-Goals:
  - Implement runner/preflight/manifest tooling in this change.
  - Automate policy promotion without human approval.

## Decisions
- Decision: Runner artifacts are the sole evidence of execution.
  - Rationale: Deterministic evidence avoids ambiguity and enables offline review.
- Decision: Preflight failures MUST result in BLOCKED outcomes with handoff.
  - Rationale: Avoids wasting execution time and prevents unsafe automation.
- Decision: Guard manifest is machine-readable and required for meta-guard runs.
  - Rationale: Eliminates manual guard aggregation and reduces drift.
- Decision: Policy promotion is proposal-only with explicit human approval.
  - Rationale: Prevents unsafe auto-enforcement.

## Risks / Trade-offs
- Risk: Initial standardization slows early iteration.
  - Mitigation: Phase rollout (P3 governance first, P4 platformization, P5 evolution).

## Migration Plan
- Phase 1: Publish SSOT and contracts under `docs/mswea/`.
- Phase 2: Implement runner/preflight tooling and policy pack compiler.
- Phase 3: Implement manifest tooling, templates, and evolution pipeline.

## Open Questions
- Should the guard manifest live under `docs/` or a dedicated config directory (e.g., `config/mswea/`)?
- Do we need a dedicated CLI name for the runner (e.g., `mswea-runner`)?
