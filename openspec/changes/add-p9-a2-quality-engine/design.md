## Context
`P9-A1` already defines the first gate for opening validity. What is still missing is a second gate that can reject text which is structurally valid but still weak, hollow, incoherent, or commercially inert. This change defines that second gate as a deterministic proxy contract without mutating any runtime surfaces.

This proposal must also avoid subsystem drift. `P9-A2` is not a replacement for `openspec/specs/eval/scene_quality_predictor_spec.md`; that evaluator remains an evaluation subsystem. `P9-A2` is a loop-level fail-closed revision gate.

## Goals / Non-Goals
- Goals:
  - Define `P9-A2` as a deterministic proxy quality gate that runs after `P9-A1`.
  - Freeze contract-safe placement so future implementation can attach quality outputs without rewriting `P8` outer shape.
  - Freeze fail codes, hollow-progress semantics, commercial-proxy limits, prompt-side boundaries, and future implementation verification.
- Non-Goals:
  - Implement runtime code.
  - Create test files.
  - Replace the existing `scene_quality_predictor` evaluator.
  - Introduce new API, DB, UI, module, or prompt-source surfaces.

## Decisions
- Decision: `P9-A1 = first gate`; `P9-A2 = second gate`.
- Decision: `opening-quality pass != quality pass`; structurally valid but low-quality text must still fail closed in future implementation.
- Decision: `P9-A2` is a deterministic proxy gate, not a semantic judge, hidden evaluator, or black-box editorial model.
- Decision: future implementation placement is additive only and MUST NOT add any new top-level key to `run_revision_to_nextgen_loop()`.
- Decision: future implementation touch surface is limited to `revision_decision_builder_v1.py`, `revision_to_nextgen_loop_v1.py`, `payload_v3_nextgen_builder_v1.py`, `story_engine_service.py`, and `backend/tests/p9/test_quality_engine_v1.py`.
- Decision: future prompt-side quality constraints are weak guidance only, revision-driven only, and MUST NOT override opening-engine behavior or prompt source files.
- Decision: this proposal uses only `workflow` and `prompt_engine` delta specs; `eval` specs remain read-only and are referenced only to prevent subsystem drift.

## Risks / Trade-offs
- A quality gate that overreaches into semantic judging would become unverifiable and drift away from repo governance. This proposal avoids that by freezing deterministic textual proxies only.
- A quality gate that rewrites the `P8` outer contract would force recertification across multiple already sealed lanes. This proposal avoids that by freezing additive placement only.
- Reusing `scene_quality_predictor` as the primary design would blur evaluator responsibilities and loop-gate responsibilities. This proposal keeps those boundaries separate.

## Migration Plan
1. Approve this proposal-only change.
2. Open a separate implementation card if and only if this change is accepted.
3. Implement deterministic proxy evaluators in the agreed four backend service files plus one backend proof test file.
4. Attach future quality outputs additively inside existing revision carriers.
5. Run the planned future implementation closure judge.

## Future Implementation Verification Plan
This command is frozen here as the planned future implementation closure judge only. It is not executed in this proposal-only card.

```bash
bash -lc '
./.venv/bin/python -m pytest --no-cov -q \
backend/tests/p9/test_quality_engine_v1.py \
backend/tests/p9/test_hook_opening_engine_v2.py \
backend/tests/p8/test_revision_to_nextgen_loop_v1.py \
backend/tests/prompt_engine/test_e2e_full_loop_v1.py \
backend/tests/writingdesk/test_evaluator_writingdesk_feedback_proof_v1.py
'
```

## Blocked Conditions For Future Implementation
If future implementation requires any of the following, it must stop or split into another card instead of widening scope:
- prompt source mutation
- new router or API surface
- new module creation
- top-level `P8` contract rewrite
- semantic judge or hidden evaluator behavior
- UI work mixed into the backend quality gate
