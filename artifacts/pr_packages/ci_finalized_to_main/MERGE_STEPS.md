# Merge Steps (No-UI) — ci/finalized → ns-sys-agent-041-runner-bridge-v1

## Preconditions
- Review checklist completed and approved.
- Working tree clean.
- Remote bshare available.

## Steps
1) Fetch latest:
   git fetch bshare --prune

2) Create a merge workspace from main:
   git checkout main
   git pull --ff-only bshare main

3) Merge ci/finalized into main (no fast-forward for audit trail recommended):
   git merge --no-ff bshare/ci/finalized -m "merge: ci/finalized → ns-sys-agent-041-runner-bridge-v1 (NS-AUTO P0/P1)"

4) Run any required guards/tests (optional if already validated):
   # example:
   # ./scripts/guards/<your-meta-guard>.sh

5) Push main:
   git push bshare main

## Rollback
- Revert the merge commit:
  git revert -m 1 <merge_commit_sha>
  git push bshare main
