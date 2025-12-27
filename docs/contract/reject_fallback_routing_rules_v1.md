# Reject Fallback Routing Rules v1 (SSOT, READ-ONLY)

## Scope
These rules define the ONLY fallback routing decisions for Reject outcomes. Rules MUST be complete and non-overlapping.

## Fallback Routing (MUST)
- G2 (Spec/SSOT missing) → Architect
- G0/G1 (workspace/scope/deps/tag policy) → Builder
- G4 (compile/import/pytest fail and scope-local fixable) → Codex
- GX (environment/tool/permissions/shell variance) → Human or Builder+Human (per router output)

## Coverage (MUST)
- Rules MUST cover G0–G5 and GX without overlap.

## Non-Bypass Clause (MUST)
- Router output MUST determine fallback level; manual overrides are forbidden.

## Cross-References
- Task Closed criteria: `docs/contract/task_closed_criteria_v1.md`
