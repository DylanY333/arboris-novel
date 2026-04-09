# TaskMap v2 Finalization (2026-03-01)

## Scope
This document freezes the v2 operational contract for Novel System autonomous iteration on dual Macs.

- Execution: MAC_A_FACTORY
- Governance and Plane writeback: MAC_B_PLANE
- Dispatch contract: `oc_dispatch_codex_job_v4.sh`

## What Changed From v1

1. Added explicit state machine (`BACKLOG -> READY -> DISPATCHED -> VERIFYING -> DONE`).
2. Added eligibility rules for auto-run (READY + dependencies done + ALLOW_FILES present).
3. Added retry budget (3 attempts with escalating backoff).
4. Added Plane status mapping and idempotency key (`task_id`).
5. Added EP-04 for continuous autonomous loop governance.

## Locked Policies

- Only tasks with `auto_run=true` and state `READY` can be dispatched automatically.
- Every run must emit evidence packet and preserve dispatch stdout.
- On retry exhaustion, task moves to `BLOCKED`, not silently dropped.
- Reviewer guard is mandatory: no untracked files and allowlist-only diffs.

## First Execution Wave (v2)

1. `T-0101` Dispatch v4.3 with v2 artifacts allowlist.
2. `T-0102` Reviewer guard strictness validation.
3. `T-0201` Plane endpoint/auth lock and idempotent writeback verification.

## Operator Kickoff Commands

On MAC_B_PLANE:

```bash
export JOB_ID="PRD-TASKMAP-V2-$(date +%Y%m%d_%H%M%S)"
export REPO_ON_MACA="/Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced"
cat > "$HOME/oc_jobs/${JOB_ID}.taskcard.md" <<TASK
TaskCard|PRD-TASKMAP-V2-APPLY-001
ALLOW_FILES: docs/taskmaps/taskmap_openclaw_novel_system_v2.json, docs/taskmaps/taskmap_openclaw_novel_system_v2.md
A|Goal
Apply and verify TaskMap v2 artifacts in repo.
B|Constraints
- Only edit ALLOW_FILES
- No untracked files
C|Plan
- Validate JSON syntax
- Validate docs coherence
- Emit evidence packet
D|Deliverables
- dispatch stdout path
- OK_LOG path
TASK

/Users/dylanyeh/bin/oc_dispatch_codex_job_v4.sh "$JOB_ID" "$REPO_ON_MACA" "$HOME/oc_jobs/${JOB_ID}.taskcard.md" \
  "$REPO_ON_MACA/docs/taskmaps/taskmap_openclaw_novel_system_v2.json"
```

## Exit Criteria (Definition of Finalized)

- v2 JSON and markdown both committed in primary repo.
- T-0101 and T-0102 both marked `DONE` in next status sync.
- Evidence packet exists in `~/plane_import/handoff_outbox/` for this finalization wave.
