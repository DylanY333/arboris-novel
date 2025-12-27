# P0 Retag Execution Policy v1 (SSOT, READ-ONLY)

## Allowed Branches (MUST)
- Retag MAY run on branches matching `task/*` during System Construction Phase.
- `main` remains the authoritative target; after merge, tags MUST point to main HEAD.

## Safety Constraints (MUST)
- Retag MUST be limited to P0 allowlist tags as defined by existing P0 tag policy and `docs/contract/tag_head_policy_v1.md`.
- Workspace MUST be clean (no untracked or modified files).
- Retag MUST emit stdout evidence.

## Non-Allow Conditions (MUST)
- Branches not matching `task/*` MUST NOT allow retag.
- Non-P0 tags MUST NOT be retagged.

## Relationship to Autotest (MUST)
- During construction phase, autotest retag MAY pass on non-main only when this policy applies.

## Audit (MUST)
- Retag must record: commit hash, tag list, and branch name.
