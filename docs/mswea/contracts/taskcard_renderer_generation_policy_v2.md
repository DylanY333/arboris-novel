# TaskCard Renderer Generation Policy v2

Status: ACTIVE
Policy ID: taskcard_renderer_generation_policy_v2

## A｜Goal

Define TaskCard generation policy v2 for deterministic TaskCard rendering with
research-first evidence and a default PM backlog signal block for TaskMap
reconciliation coverage.

## B｜SSOT References

MUST align with:
- docs/mswea/contracts/taskcard_renderer_ssot_v1.md (read-only)
- docs/mswea/contracts/codex_taskcard_header_ssot_v1.md
- docs/mswea/contracts/codex_taskcard_execution_ssot_v1.md
- docs/mswea/contracts/factory_guard_exec_policy_v1.md
- docs/mswea/contracts/evidence_pack_contract_v2.md

Required tags:
- mswea-factory-v2.7-render-002r-prop-v1
- mswea-factory-v2.7-taskmap-reconciliation-gate-v1
- mswea-factory-v2.7-hooks-research-hardgate-v1

## C｜Scope Lock

This policy is append-only and MUST NOT modify existing SSOT content.

## D｜Deterministic Output

Deterministic output is REQUIRED for TaskCard generation. Use stable ordering
for blocks and fixed tokens. Marker: DETERMINISTIC_OUTPUT.

## E｜Research-First

Research evidence MUST be tracked at:
- docs/mswea/research/P0-RENDER-002.github_search.md

## F｜Guard

Guard script:
- ./scripts/guards/mswea_taskcard_generation_policy_v2_run_all.sh

## G｜PM Backlog Signal Block (Default)

The PM backlog signal block is REQUIRED and MUST be emitted as a default block.
It MUST include the following tokens verbatim in the block payload.

PM_BACKLOG_SIGNAL_BLOCK
- ./scripts/guards/mswea_taskmap_reconciliation_v1_run_all.sh
- docs/mswea/evidence/taskmap_reconciliation_v1.json
- AUTHORITATIVE_SOURCE
- BACKLOG_TOTAL
- BACKLOG_BY_TRACK
- REASON=TASKMAP_SCHEMA_MISMATCH

## H｜Output Rules

- Always include the PM_BACKLOG_SIGNAL_BLOCK in TaskCard output.
- Always link the authoritative taskmap reconciliation gate evidence.
- Maintain stable headings and block ordering across runs.
