# Change: add P9-A2 quality engine

## Why
P9-A1 currently proves opening validity, but structurally valid revision outputs can still be hollow, weakly commercial, or low in sustained reader pull. The repo needs a spec-first definition of a second deterministic quality gate before any implementation work is allowed.

## What Changes
- Define `P9-A2` as a proposal-only deterministic proxy quality gate that runs after `P9-A1` and before a future revision loop pass decision.
- Freeze the future interfaces, fail codes, hollow-progress semantics, commercial-viability limits, additive placement rules, and future verification plan.
- Freeze a prompt-side weak-constraint contract for `build_quality_constraint_block(...)` without allowing prompt-source mutation or opening-engine override.
- Record future implementation scope and stop rules, while keeping all runtime surfaces untouched in this card.

## Impact
- Affected specs: `workflow`, `prompt_engine`
- Affected code: none in this card
- Untouched runtime surfaces in this card: `backend/**`, `frontend/**`, `docs/arch/**`, `docs/ssot/**`, `docs/taskmaps/**`, `docs/mswea/taskcards/**`, `task_registry/**`
- Future implementation surface only (not touched here): `backend/app/services/prompt_engine/revision_decision_builder_v1.py`, `backend/app/services/prompt_engine/revision_to_nextgen_loop_v1.py`, `backend/app/services/prompt_engine/payload_v3_nextgen_builder_v1.py`, `backend/app/services/story_engine_service.py`, `backend/tests/p9/test_quality_engine_v1.py`

No runtime implementation, test creation, or code mutation is permitted in this card.

This proposal does not bless `P9-A2` as the next legal implementation card and does not change current brief truth.
