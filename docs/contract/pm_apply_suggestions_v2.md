# pm_apply_suggestions v2 (SSOT, READ-ONLY)

## Purpose
pm_apply_suggestions v2 defines the only allowed apply behavior for PM tooling. It is strictly governed by Task Closed criteria (C1–C5) and MUST be mechanically verifiable.

## Apply Eligibility Gate (MUST)
- Apply MUST be allowed only when the task is Closed under C1–C5 as defined in `docs/contract/task_closed_criteria_v1.md`.
- For C3 (P0) tasks, apply MUST require BOTH:
  - `p0_autotest` PASS evidence
  - `tag=HEAD` evidence
- If the task does not meet the applicable Closed criteria, apply MUST FAIL (no soft-warn).

## Writable Scope (MUST)
Apply MAY write ONLY to the following paths:
- `module_maps/`
- `pm_reviews/`
- Explicit apply zones tagged as `apply_zone` by path definition

Apply MUST NOT write to any of the following:
- Baseline/SSOT sources (contracts/specs/open-specs)
- Guard scripts
- CI/workflows
- Any path outside the writable scope list above

## Evidence Requirements (MUST)
Every apply operation MUST include evidence references for traceability:
- Guard stdout reference (path or log pointer)
- Commit hash (required) and tag (if applicable by C-class)

## Idempotency & Safety (MUST)
- Reapplying the same suggestion MUST produce no diff.
- Apply MUST NOT overwrite non-apply content.
- Apply MUST preserve existing content outside explicit `apply_zone` sections.

## Failure Modes (MUST)
- Eligibility gate not satisfied → MUST FAIL.
- Writable scope violation → MUST FAIL.
- Missing evidence → MUST FAIL.

## Audit Trail (MUST)
Apply MUST be fully traceable, including:
- Who applied
- When applied
- Why applied
- What was applied (file paths and sections)

## Cross-References
- Task Closed criteria: `docs/contract/task_closed_criteria_v1.md`
- Task → CI mapping: `docs/contract/task_to_ci_mapping_v1.md`
