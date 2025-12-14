# Revision Scope — Governance Boundary (Spec-only)

This document freezes Revision Scope as a **governance-only boundary**. It clarifies when a Revision MAY be considered and what SSOT-backed context can be referenced. It explicitly avoids implementation guidance.

> Reviewer Projection (Hard):
> - Governance scope only; do **not** imply schema/API/slot/carrier updates.
> - Every token/path in this spec MUST be provable via repo-local SSOT evidence (files listed in §6).
> - This spec intentionally avoids asserting any `payload_v3` sub-paths (e.g., warnings) without SSOT proof; reviewers should verify this via EVD-4.

## 1. Purpose

This spec defines the **governance boundary** for Revision Scope. It clarifies:
- **When** a Revision is permitted to be triggered
- **What minimum context** a Revision may reference (reference-only)

This spec is governance-only. It does **not** define execution steps, algorithms, retries, loops, or write-back behavior.

## 2. Definitions (Governance Only)

- **Revision**: a governance permission to consider improving a target output using existing, SSOT-proven context (reference-only).
- **Revision Trigger**: a permitted governance condition that allows a Revision to be initiated.
- **Minimal Context**: the smallest SSOT-backed context that a Revision may reference.

## 3. Allowed Trigger Conditions (Governance Permissions)

A Revision MAY be permitted **only** under the following governance conditions:

1. **Evaluator-indicated quality insufficiency**
   - `evaluator_context` indicates insufficient quality, inconsistency, conflict, or a clear violation (canonical keys only).
   - This is a permission category, not a deterministic rule set.
   - No new evaluator keys or paths are introduced.

2. **Explicit conflict or inconsistency**
   - `evaluator_context` indicates internal inconsistency or conflict significant enough to justify revision consideration (canonical keys only).
   - Governance permission only; no execution logic is defined.

3. **Explicit violation indication**
   - `evaluator_context` indicates a violation that warrants revision consideration (canonical keys only).
   - Absence of such indication MUST NOT auto-trigger Revision.

### Explicitly Not Allowed as Triggers

- Missing data
- Non-critical suggestions
- Implicit heuristics or assumptions
- Warnings (semantic prohibition only; no `payload_v3` sub-path is asserted)

Warnings are not allowed as revision triggers. This statement is semantic-only and MUST NOT be interpreted as asserting or referencing any concrete `payload_v3` sub-paths.

## 4. Minimal Readable Context (Reference-only)

Revision Scope is **consume-only / reference-only / no-mutation** and MAY reference **only** the following SSOT-backed context to support auditability:

- **Scenario History (read-only)** per `openspec/specs/workflow/scenario_history_spec.md` and `openspec/specs/workflow/scenario_history_ssot_spec.md`, ensuring canonical lineage for each scene/chapter review.
- **`payload_v3` snapshot (reference-only)** per `openspec/specs/story_engine/storyengine_glue_spec.md`. Governance clarification (normative): `payload_v3` is referenced strictly as a snapshot; this spec makes no assumptions about sub-paths under `payload_v3` unless separately proven by SSOT.

### A) evaluator_context (reference-only)

- `evaluator_context` canonical keys as defined by `openspec/specs/eval/evaluator_v1_spec.md`.
- Governance rule: reference only SSOT-proven canonical keys; do not invent paths.

### B) decision_trace (reference-only)

- `decision_trace` as defined in `openspec/specs/rag/orchestrator_trace_explain_spec.md`.
- Scope clarification:
  - `decision_trace` refers to orchestration response context.
  - `decision_trace` is **not** a `payload_v3` slot and MUST NOT be treated as one.

### Required Operating Policies (Hard)

- **consume-only**: inputs are read-only.
- **reference-only**: no transformation or enrichment.
- **no-mutation**: no in-place changes; no side effects.
- **best-effort**: missing optional SSOT elements are treated as unavailable.
- **non-fail-closed**: absence of optional context MUST NOT force failure.

## 5. Prohibitions / Non-goals (Hard)

Revision Scope governance MUST NOT:
- write back to `payload_v3` or any other carrier.
- add, modify, or imply any schema, API, slot, carrier, or storage.
- introduce new tokens, paths, or identifiers.
- imply automatic retries, loops, or fail-closed behavior.

### Explicit Non-Assumptions (Hard Examples)

The following MUST NOT be assumed, promised, or required as canonical identifiers without SSOT proof:
- `warnings[]`
- `errors[]`
- `reason_code`
- `request_id`
- `work_id`
- `scene_id`

## 6. Evidence Gate (Repo-local SSOT Only)

All claims in this spec MUST be verifiable using repo-local SSOT evidence only.

The following commands are the required evidence anchors for this spec:

```bash
cd "$(git rev-parse --show-toplevel)"

echo "=== EVD-1 evaluator_context canonical keys ==="
rg -n "clarity_coherence" openspec/specs/eval/evaluator_v1_spec.md
sed -n '1,160p' openspec/specs/eval/evaluator_v1_spec.md

echo "=== EVD-2 decision_trace SSOT (orchestration response context) ==="
rg -n "decision_trace" openspec/specs/rag/orchestrator_trace_explain_spec.md
sed -n '1,220p' openspec/specs/rag/orchestrator_trace_explain_spec.md

echo "=== EVD-3 payload_v3 slot inventory (snapshot reference-only) ==="
rg -n "^## 2\\. Payload v3" openspec/specs/story_engine/storyengine_glue_spec.md
sed -n '1,220p' openspec/specs/story_engine/storyengine_glue_spec.md

echo "=== EVD-4 hard grep: forbidden payload_v3 sub-path assumptions ==="
rg -n "payload_v3\\.orchestrator_context\\.warnings" openspec/specs/workflow/revision_scope_spec.md || true

echo "=== VALIDATION (ONE command) ==="
openspec validate --strict
```

## 7. Acceptance Checklist

- [ ] Only one file added: `openspec/specs/workflow/revision_scope_spec.md`
- [ ] No new token/path/identifier introduced
- [ ] All referenced tokens are SSOT-proven via repo-local evidence
- [ ] No schema/API/slot/carrier changes implied
- [ ] Reviewer can validate line-by-line with diff/full content and stdout only
