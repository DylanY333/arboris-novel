# NS-SKILL-TO-TASKCARD-001 Alignment Patch v1

## Purpose
- Turn the Skill-to-TaskCard generator into a family-scoped, independently verifiable draft generator.
- Keep the generator draft-only while proving token gate, wave gate, deterministic mapping, and taskcard-contract alignment.

## Input Contract
- Required report fields:
  - `schema`
  - `status`
  - `target`
  - `gaps`
  - `recommendations`
  - `evidence`
- Direct CLI use without orchestrator token is invalid.
- `NS_ORCH_WAVE_STATUS` must be `READY` or `COMPLETE`.

## Alignment Rules
- The generator remains draft-only and must not admit output into the governed queue.
- Output JSON must include:
  - `task_id`
  - `title`
  - `source_skill`
  - `gap_type`
  - `target_module`
  - `priority`
  - `goal`
  - `why_now`
  - `scope_lock`
  - `scope`
  - `evidence_refs`
  - `evidence`
  - `acceptance_criteria`
  - `dedupe_key`
- Markdown output must keep the `A/B/C/D/E` taskcard structure and surface both `Scope` and `Evidence`.
- Mapping remains deterministic:
  - docker -> `truth_drift`
  - prompt -> `prompt_drift`
  - pipeline/missing_hop/link -> `missing_link`
  - legacy -> `legacy_dependency`
  - taskmap -> `taskmap_inconsistency`
  - otherwise -> `runtime_gap`

## Non-Goals
- No Plane writeback.
- No queue admission.
- No dedupe engine.
- No auto-claim or auto-seal.
