# Evidence Pack Contract v2

## Required Outputs
Each TaskJob MUST emit all four artifacts:
- changes.cached.patch
- evidence.stdout
- status.json
- handoff.json

## Path Template
Artifacts MUST use a task-scoped path template:
- artifacts/<task_id>/changes.cached.patch
- artifacts/<task_id>/evidence.stdout
- artifacts/<task_id>/status.json
- artifacts/<task_id>/handoff.json

## ONE Command Replay
A single command MUST reproduce the PASS/FAIL decision with exit code as the only gate.

## Stdout Capture
Stdout MUST be saved to evidence.stdout in full; truncated or pasted fragments are non-compliant.
