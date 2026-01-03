# CI Finalized PR (ci/finalized → main)

## Purpose
This PR merges CI-finalized commits into main. The finalize branch is CI-only.

## Source
- Compare: `ci/finalized`
- Base: `main`

## Included Finalize Commits
List the finalize commits (auto(ci): finalize <TASK_ID>), if any:

- auto(ci): finalize <TASK_ID>
- auto(ci): finalize <TASK_ID>

## Scope Verification
Confirm all changed files are within allowed task scope:

- [ ] Only allowed paths were changed
- [ ] No openspec/** or .git/** changes
- [ ] No direct task/* branch commits included

## Evidence
- [ ] Guard PASS for each task (stdout reference)
- [ ] DONE markers present for each task
- [ ] CI finalize flow completed without violations

## Risk & Rollback
- Risk level: Low / Medium / High
- Rollback: Revert the finalize commits on main

## Governance
- Commit: CI ONLY
- Merge: Human reviewer only
- Decision owner: Human reviewer

