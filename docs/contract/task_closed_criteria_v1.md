# Task Closed Criteria v1 (SSOT)

This SSOT defines the mandatory criteria C1–C5 for marking a task as Closed (Done).
All criteria are mutually exclusive; pick exactly one per task.

## C1 — Spec-only Delta
Definition:
- Spec-only change with no runtime behavior changes.

MUST:
- Spec file exists and is rg-hittable.
- No runtime files modified.
- Evidence: commit hash + file path list.

MUST NOT:
- Mark Done if any runtime file is modified.

## C2 — Implementation (Non-P0)
Definition:
- Implementation work that is not on the P0 path.

MUST:
- Scope clean (only allowed files changed).
- Guard for the task exits 0.
- Evidence: guard stdout + exit=0.

MUST NOT:
- Mark Done without guard PASS.

## C3 — Implementation (P0)
Definition:
- Implementation on the P0 path.

MUST:
- P0 autotest PASS.
- Tag=HEAD for required P0 tags.
- Evidence: P0 autotest stdout + exit=0, tag=HEAD listing.

MUST NOT:
- Mark Done if P0 autotest is missing or failing.

## C4 — Governance / Tooling (Non-P0)
Definition:
- Governance or tooling work that does not affect P0 runtime.

MUST:
- Scope clean (only allowed files changed).
- Guard exits 0 if provided, otherwise spec evidence is required.
- Evidence: guard stdout + exit=0 (if guard exists), or spec evidence.

MUST NOT:
- Mark Done if it alters P0 runtime paths.

## C5 — Hotfix / Recovery
Definition:
- Emergency rollback or recovery task.

MUST:
- Clear rollback/restore intent in commit message.
- Evidence: guard stdout (if exists) + rollback note + affected tag/commit.

MUST NOT:
- Mark Done if recovery target is unclear.

## Evidence Requirements (Generic)
- Evidence MUST be captured as stdout and/or explicit file paths.
- Evidence MUST be deterministic and reproducible.

## Prohibitions
- A task MUST NOT be marked Done if its criteria are unmet.
- pm_apply MUST NOT write baseline before the task is Closed.

## Relationship to TaskID / CI Level
- TaskID → CI Level mapping MUST follow task_to_ci_mapping_v1.md.
- This spec references that mapping; it MUST NOT redefine it.

## Match Rule
- If multiple criteria appear applicable, STOP and open a new spec-only delta.
