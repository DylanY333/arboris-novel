# Task Isolation Contract v1

## Worktree Path Template
- worktrees/<task_id>/<job_id>

## Branch Naming
- task/<task_id>
- job/<task_id>/<job_id>

## Venv / Cache Namespace
- venv: .venv/<task_id>/<job_id>
- cache: .cache/<task_id>/<job_id>

## Cleanup Rules
- PASS: remove worktree and job-scoped venv/cache
- FAIL: retain artifacts, remove worktree and job-scoped venv/cache
- ABORTED: remove worktree and job-scoped venv/cache
