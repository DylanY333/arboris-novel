# OpenSpec Change Proposal
Change-ID: mswea-040-entry-dedup-enforcement-v1
Capability: workflow
Type: spec-only governance (no runtime change in this change)
Status: PROPOSED

## Summary
Introduce an entry-level de-dup enforcement contract for MSWEA intake:
- Define canonical_key and normalization rules (deterministic).
- Define an entry enforcement point (accept/reject DUP before enqueue).
- Define canonical index contract (minimal local artifact index).

## Motivation
Current de-dup behaviors exist downstream (queue/drafter/finalize) as best-effort SKIP, which:
- Allows duplicate candidates to enter the pipeline.
- Pushes duplicate detection to later stages.
- Increases noise and review cost.

Entry-level enforcement turns de-dup into a contract and makes it mechanically verifiable.

## Non-Goals
- No implementation code changes in this change.
- No changes to existing CI finalize governance.
- No changes to queue/pr drafter logic in this change.

## Governance Rules (MUST)
- Duplicate inputs MUST NOT be enqueued.
- De-dup MUST be deterministic.
- De-dup decision MUST be auditable (canonical index record).
- Downstream components MUST NOT introduce new de-dup logic (they may keep existing SKIP behavior until a later cleanup task).

## Deliverables
- spec.md defining canonical_key, normalization, index schema, enforcement semantics, and verifier expectations.
- tasks.md listing post-approval implementation tasks as separate TaskCards.
