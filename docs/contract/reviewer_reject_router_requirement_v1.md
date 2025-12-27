# Reviewer Reject Router Requirement v1 (SSOT, READ-ONLY)

## Router Evidence Requirement (MUST)
- Any Reject (FAIL) response MUST include:
  - Router stdout (raw)
  - Evidence reply pack (stdout + exit code)
- Missing router stdout or evidence reply pack MUST invalidate the Reject.

## Non-Bypass Clause (MUST)
- Manual routing decisions MUST NOT bypass router output.
- Rejects MUST NOT specify fallback level without router evidence.

## Artifacts Linkage (Reference Only)
- Task Closed criteria: `docs/contract/task_closed_criteria_v1.md`
- Evidence reply pack requirement: `docs/contract/pm_apply_suggestions_v2.md`
