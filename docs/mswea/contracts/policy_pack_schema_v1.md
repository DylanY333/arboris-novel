# Policy Pack Schema v1

## Purpose
Define the policy pack output produced after each runner execution.

## Required Outputs
A policy pack MUST include:
- `policy_pack.md`: human-readable summary
- `policy_pack.json`: machine-readable index

## policy_pack.md (Required Sections)
- Run metadata (task_id, job_id, timestamp, repo hash)
- Evidence links (stdout artifact path, exit code)
- PASS/FAIL/BLOCKED summary
- Failure summary and suggested next actions
- Trend notes (if available)

## policy_pack.json (Required Fields)
- version (string): schema version
- run_id (string): unique run identifier
- task_id (string)
- job_id (string)
- status (string): PASS|FAIL|BLOCKED|ABORT|ASSUMPTION_BREAK
- evidence (object): stdout artifact path, exit code, metadata path
- failures (array): failure entries (if any)
- blocked (object): taxonomy category and handoff fields (if any)
- trends (array): optional trend summaries

## Promotion Rules
- Any proposed policy updates MUST be recorded as proposals only.
- Enactment requires explicit human approval.
