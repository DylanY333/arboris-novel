# Title
[MSWEA] <short title> (ci/finalized → main)

## Context
- change_type: <governance | automation | ops | mswea>
- source_branch: ci/finalized
- target_branch: main
- status: PROPOSAL (NOT MERGED)
- decision_owner: Human reviewer

## Scope

**Allowed paths**
- <list allowed globs>

**Explicitly forbidden**
- openspec/**
- backend/**
- .git/**

This PR is limited to the Allowed paths. Forbidden paths will not be touched.

## Proposed Changes (High-level)
- <bullet list, objective, no “should/recommend” language>

## Evidence
**Single command(s) only (script stdout).** Paste the exact command(s) and attach stdout.

Example:
```bash
./scripts/guards/<guard_name>.sh
```

Stdout summary:
- <PASS/FAIL + key lines>

## Risk & Rollback
- Risk level: Low / Medium / High
- Rollback: Revert merge commit or drop branch (no runtime state changes)

## Governance
- Commit by agent: NOT PERFORMED
- Finalize commits: CI ONLY (ci/finalized)
- Merge: NOT PERFORMED
- Branch roles:
  - task/* = candidate (human/agent)
  - ci/finalized = CI-only finalize/merge source
  - main = stable release
