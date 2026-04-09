# SPEC-NS-ROLLOUT-QA-001

## Goal
- Define the full-book QA bar for the corrective rollout after the pilot proved viability.
- Separate `rollout quality PASS` from `release/cutover PASS`.

## QA Scope
- 15-chapter content quality
- route beat chain realization
- voice separation and forbidden decision pattern checks
- cross-surface narrative truth after rollout
- durable retention and authority propagation
- board reason-code output

## Required Board Semantics
- `rollout_status`: `PASS|FAIL`
- `cutover_status`: `HOLD|GO`
- `cutover_status` must stay `HOLD` while stability remains `FAIL`

## Reason Codes
- `NG-ROLLOUT-001` middle-layer leak not cleared in chapters 4-15
- `NG-ROLLOUT-002` 15-chapter skeleton repetition unresolved
- `NG-ROLLOUT-003` route beat chain incomplete
- `NG-ROLLOUT-004` pilot chapter regression
- `NG-ROLLOUT-005` narrative UX rollout mismatch
- `NG-ROLLOUT-006` continuity break across pilot and rollout chapters
- `NG-HOSTLOCK-001` host boundary or sentinel failure
- `NG-DURABLE-001` durable retention failure
- `RH-STAB-001` rollout green but 48h stability window still blocks cutover

## Acceptance
- QA packet emits reason codes only.
- Board consumes reason codes only.
- No freeform verdict text is allowed to override reason-code outcomes.
