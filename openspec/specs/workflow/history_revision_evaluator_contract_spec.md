# History ↔ Revision ↔ Evaluator Interaction Contract (Reference-Only)

## 1. Scope & Non-Goals

This specification defines a **reference-only interaction contract** between **History**, **Revision**, and **Evaluator**.

**Scope**
- This spec **only** defines:
  - Allowed **read-only views** an Evaluator may reference.
  - Reference-only interaction semantics during a Revision trigger.
- This spec does **not** define execution logic, mutation rules, or data production.

**Non-Goals**
- This contract **MUST NOT** imply or introduce any:
  - schema
  - API
  - slot
  - carrier
  - canonical identifier
  - new path or metadata

> **Normative statement**  
> This contract is reference-only; it MUST NOT imply schema/API/slot/carrier changes.

---

## 2. Evaluator Allowed Read View (History)

The Evaluator is permitted to **reference** (consume-only, no-mutation) the following **verbatim canonical elements**, and nothing else.

### 2.1 Payload v3 Snapshot (Reference-Only)

- The Evaluator MAY reference a **snapshot** of `payload_v3`
- Slot names and structure MUST strictly follow existing canonical definitions in:
  - `openspec/specs/story_engine/storyengine_glue_spec.md`
- This spec does **not** introduce or promise any additional payload slots.

### 2.2 Evaluator Context (Canonical Keys Only)

- The Evaluator MAY reference `evaluator_context`
- Allowed keys are **verbatim canonical keys** defined in:
  - `openspec/specs/eval/evaluator_v1_spec.md`
- No derived, inferred, or renamed keys are allowed.

### 2.3 decision_trace (Orchestration Response Reference)

- The Evaluator MAY reference `decision_trace` **only** as an orchestration response context.
- `decision_trace` semantics are defined exclusively by:
  - `openspec/specs/rag/orchestrator_trace_explain_spec.md`
- `decision_trace`:
  - MUST NOT be interpreted as a `payload_v3` slot
  - MUST NOT imply persistence, mutation, or canonical identity

---

## 3. Revision Trigger: Minimal Referenceable Context

When a Revision is triggered, the Evaluator MAY reference **only**:

- A read-only snapshot of:
  - `payload_v3` (existing canonical slots only)
  - `evaluator_context` (canonical keys only)
  - `decision_trace` (reference-only, orchestration context)

No additional identifiers, request-scoped ids, or revision-specific fields are allowed.

---

## 4. Explicit Prohibitions (Reviewer Projection Guards)

This spec **explicitly does NOT**:

- Promise or introduce:
  - `payload_v3.orchestrator_context.warnings[]`
- Declare or require:
  - `request_id` as a canonical identifier
  - `work_id` or `scene_id`
- Add or imply:
  - any new slot, carrier, schema, API, or path

If a token or path is **not provable by repo-local SSOT evidence**, it MUST NOT appear in this spec.

---

## 5. Evidence Source Lock (Normative)

All references in this contract MUST be verifiable via **repo-local SSOT files**.

- Payload v3 slots:
  - `openspec/specs/story_engine/storyengine_glue_spec.md`
- Evaluator context keys:
  - `openspec/specs/eval/evaluator_v1_spec.md`
- decision_trace semantics:
  - `openspec/specs/rag/orchestrator_trace_explain_spec.md`

No external documentation, inference, or projection is permitted.
