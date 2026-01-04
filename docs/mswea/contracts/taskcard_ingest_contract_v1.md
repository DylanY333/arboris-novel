# TaskCard Ingest Contract v1

## Purpose
Define how TaskCards are ingested and transformed into TaskJobs.

## Required TaskCard Fields (MUST)
- A (Goal)
- B (Workspace Policy)
- C (Scope Lock)
- D (Evidence Command Pack)
- E (Submission Pack)
- Scope
- Evidence

## Error Classification (MUST)
- INVALID_FORMAT
- MISSING_SCOPE
- MISSING_EVIDENCE

## Identifier Rules
- TaskID: human-facing identifier in the TaskCard header
- JobID: unique runtime identifier derived from TaskID + timestamp

## Handoff Requirements (MUST)
Handoff MUST include:
- last_cmd
- next_steps
- blockers
