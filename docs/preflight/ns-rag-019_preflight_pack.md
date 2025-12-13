# NS-RAG-019 Preflight Pack — Test Matrix & Reviewer Checklist

## A) Scope & SSOT References
- NS-RAG-019 Spec: `openspec/specs/rag/orchestrator_trace_explain_spec.md` — “Delta v1 — Decision Trace Attachment Slot (SSOT)” governs the sole mount path and no-op behavior when disabled.
- NS-RAG-019 Delta1: same file, Attachment Rules + Minimal Container Semantics freeze determinism (no timestamps/uuids) and forbid alternate slots.
- Schema Delta references:
  - `backend/app/schemas/rag_author.py` — `AuthorOrchestratorV3Context` marks `decision_trace` optional and states trace-off omits it.
  - `backend/tests/test_rag_author_schema_decision_trace.py` — model_dump with `exclude_none=True` proves serialization drops the slot when unset.
- Single mounting path (frozen): `orchestrator_context.decision_trace` only; trace-off MUST be a no-op serialization (exclude_none).

## Evidence Excerpts (required)
- `openspec/specs/rag/orchestrator_trace_explain_spec.md` — **Delta v1 — Decision Trace Attachment Slot (SSOT)**  
  - “decision_trace MUST be attached only to `orchestrator_context.decision_trace` … (single SSOT path; no alternates).”  
  - “When trace is disabled, the response MUST NOT change: no new fields, empty objects, or null placeholders are emitted.”  
  - “Determinism… timestamps/uuids inside decision_trace are NOT allowed (unless a separate schema delta explicitly adds a deterministic clock injection rule).”
- `backend/app/schemas/rag_author.py` — **AuthorOrchestratorV3Context**  
  - “# Debug/trace only; trace-off responses should omit this (service controls no-op); no timestamps/uuids allowed.”  
  - `decision_trace: Optional[Dict[str, Any]] = None`
- `backend/tests/test_rag_author_schema_decision_trace.py` — **exclude_none serialization**  
  - `dump = payload.model_dump(exclude_none=True)` … `assert "decision_trace" not in dump["orchestrator_context"]`  
  - `assert dump["orchestrator_context"]["decision_trace"] == trace`

## B) Test Matrix (T0–T5)
- **T0 Slot existence / no-op serialization**  
  GIVEN `decision_trace` unset on orchestrator_context; WHEN response is serialized with `exclude_none`; THEN `orchestrator_context.decision_trace` is omitted and payload is byte-for-byte identical to trace-off baseline.
- **T1 Attachment path correctness**  
  GIVEN trace emission enabled; WHEN orchestration completes; THEN trace appears only at `orchestrator_context.decision_trace`, nowhere else (including `iteration.inputs.*` or top-level keys).
- **T2 Trace-off equivalence (core outputs identical)**  
  GIVEN identical inputs run once with trace-on and once with trace-off; WHEN comparing outputs after dropping `orchestrator_context.decision_trace`; THEN all remaining fields match exactly (ordering, scores, ids).
- **T3 No mutation (deepcopy inputs unchanged)**  
  GIVEN deep-copied inputs fed to trace builder/orchestrator; WHEN trace generation finishes; THEN original inputs remain unchanged (no side effects on candidates, ranking maps, material groups).
- **T4 Determinism (stable ids, no timestamp/uuid noise)**  
  GIVEN identical inputs and fixed clock/trace_id seed; WHEN rerunning twice; THEN trace_id and all trace content (ordering, metadata) are identical with no timestamps/uuids or random values.
- **T5 Content scope strictness (Spec-authorized fields only)**  
  GIVEN a produced decision_trace; WHEN validating keys; THEN it contains only Spec-approved fields (e.g., trace_id, metadata, selected_items, discarded_items, scoring_factors) and rejects any extras such as `iteration.inputs.*`, `metadata.*` additions, or new top-level keys.

## C) Reviewer Checklist (R1–R5)
- R1 Evidence excerpt pack attached (spec + schema/test paths above).
- R2 Diffs/files provided (full file or minimal diff) for trace logic/tests; unchanged files need no submission.
- R3 No new paths proof: only `orchestrator_context.decision_trace`; assert no additions under iteration.inputs or other top-level slots.
- R4 Trace-off no-op proof: serialization diff showing identical output without trace when disabled.
- R5 Determinism proof: repeat-run comparison showing stable trace_id/content and absence of timestamps/uuids.

## D) Allowed / Forbidden Summary
- Allowed: `decision_trace` only at `orchestrator_context.decision_trace`.
- Forbidden: any `iteration.inputs.*` attachment, new top-level keys, `metadata.*` extensions, timestamps, uuids, or other schema/API/path additions.

## Commands & Submission Notes
- Suggested tests for impl submission:  
  - `pytest backend/tests/test_rag_author_schema_decision_trace.py`  
  - `pytest backend/tests/services/rag/test_orchestrator_trace_builder.py -k "decision_trace"`
- Reviewer will reject NS-RAG-019-Impl submissions that omit this Preflight Pack.
