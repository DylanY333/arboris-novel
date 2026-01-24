# OpenSpec Proposal: P6-2a Batch Executor Governance v1

## Change ID
p6_2a_batch_executor_governance_v1

## Intent
- The system MUST introduce a P6 Batch Executor governance layer to support high-volume task intake, close-loop processing, and plane writeback pipeline coordination.
- The proposal SHOULD define batch executor boundaries to prevent ad-hoc task execution or bypass of governance gates.

## Non-Goals
- This change MUST NOT include executor implementation details or runtime code.
- This change MUST NOT define Plane API token issuance or rotation.
- This change MUST NOT introduce UI or operator dashboards.

## Canonical Interfaces (SSOT)
- The batch input SSOT MUST be a canonical `tasks.tsv` schema that declares fields: task_id, title, project, type, priority, status, spec_ref, owner, notes.
- The schema definition SHOULD remain declarative only; no parsing or ingestion implementation is included here.

## Security & Role Split
- MAC_A_FACTORY MUST NOT hold or read Plane API tokens.
- MAC_B_PLANE MUST be the only role permitted to read the Plane token from a fixed token file path.

## Close-loop Requirements
- The close-loop chain MUST run as an uninterrupted sequence: mechanized commit/tag -> plane writeback -> idempotency and drift evidence.
- Each phase SHOULD emit deterministic audit markers that can be traced across the chain.

## Failure Semantics
- Any failure at intake, validation, execution, or writeback MUST persist a status.json and handoff.json for deterministic recovery.
- Failure records SHOULD include request_id, step, reason_code, and timestamp.

## Compatibility
- The proposal MUST remain compatible with P6-OPS-PLANE-001, P6-1b, and P6-1c without breaking their contracts.
- Existing guard expectations SHOULD remain valid when P6 Batch Executor is added.

## Acceptance Criteria
- P6-2a is DONE only if this proposal is complete, the guard `infra_p6_2a_openspec_change_proposal_v1_run_all.sh` returns RESULT=PASS, and the tag `P6-2a-OPENSPEC-SEAL-v1` exists.
- The seal MUST be produced via the Factory mechanized commit/tag flow.
