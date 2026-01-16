# Runner Evidence Executor SSOT v2

## Purpose
Define the runner as the sole evidence executor and canonical evidence source for MSWEA runs.

## Scope
Applies to all MSWEA task executions, including local, CI, and daemon modes.

## Requirements
- Runner is the only authorized evidence executor.
- Runner inputs MUST include: `task_id`, `guard_path`, `job_id`.
- Runner outputs MUST include:
  - Full stdout capture (never truncated)
  - Exit code
  - Metadata (environment, versions, repo hash, timestamp)
- Runner artifacts are the authoritative evidence of execution.
- Local/manual runs are self-checks only; delivery MUST reference runner artifacts.

## CLI Contract
- CLI name: `mswea-runner`
- Entrypoint (current): `python3 scripts/tools/mswea_runner_v2.py ...`

## Artifact Contract
- Artifacts MUST be stored under the evidence path used by the project.
- Stdout capture MUST be written to a single artifact file per run.
- Metadata MUST accompany stdout as structured fields (json or key-value lines).

## Non-Goals
- This contract does not define guard content or policy pack schema.
