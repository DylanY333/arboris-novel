# NS-WF-005 — Scenario History & Revision Flow Scope Decomposition

## Intent
- Clarify governance scope for Scenario History vs Revision so future TaskCards stay decoupled and reviewable.
- Avoid pulling version control/diff/rollback concerns into a single task; keep Module 4 work unblocked.

## Core Problem Domains (Conceptual)
### A) Scenario History Recording
- Focus: when and at what granularity to persist scenario states, outputs, and decisions as immutable history.
- Boundaries: excludes rollback/overwrite/version selection; no regeneration behaviors.
- Rationale for separation: auditability and provenance need independent validation; mixing with revision hides data risks and complicates observability.

### B) Scenario Revision Operations
- Focus: how to traverse/compare/branch from existing history, perform selective overwrite, or trigger regeneration based on prior states.
- Boundaries: assumes history already exists and is trustworthy; does not define storage format or transport protocols.
- Rationale for separation: revision UX/flows carry higher risk (data loss, conflicting edits); isolating keeps rollback/diff semantics reviewable and prevents tight coupling to storage mechanics.

## Spec Prerequisites (must exist before opening Impl TaskCards)
- Version semantics: numbering/branching, immutability guarantees, and mutation policy for revisions vs history entries.
- Diff definition: scope of comparison (semantic vs textual), required metadata, and conflict representation.
- Lineage/provenance minimums: parent/child linking rules, source attribution, and integrity checks.
- Trust and retention rules: who/what can append, retention windows, and tamper-detection signals.
- Validation gate: if these specs are absent or incomplete, corresponding implementation TaskCards cannot start.

## Future TaskCard Draft IDs (positioning only)
- NS-WF-005-A — Scenario History Recording Spec: pin when/how history is captured and governed.
- NS-WF-005-B — Scenario Revision Operations Spec: define how revisions consume history and manage roll-forward/back behaviors.
- NS-WF-005-C — Scenario Diff & Lineage Semantics Spec: lock diff/lineage semantics consumed by both history and revision.

## Scope Boundaries / Non-Goals
- No UI/UX flows, screen states, or interaction patterns.
- No storage engine selection, schema design, or API wiring.
- No multi-user conflict resolution or concurrency strategies.
- No performance/SLO targets or scaling plans.
- No coupling to ongoing Module 4 tasks; outputs stay conceptual and unblock future governance only.
