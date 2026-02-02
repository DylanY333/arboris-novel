# Wave2 Failure Receipt Contract SSOT v1

## Purpose
Emit structured failure receipts on Wave2 failure paths for deterministic analysis.

## Output Layout
artifacts/failures/
  └─ <TASK_ID>/
      └─ <UTC_TS>/
          ├─ failure.json
          ├─ gate.txt
          ├─ reason.txt
          ├─ stdout.txt
          ├─ stderr.txt
          └─ job.json

## failure.json Schema (Required)
```
{
  "task_id": "W2-XX",
  "failure_code": "compile_error",
  "gate": "G1",
  "timestamp_utc": "2026-02-01T12:34:56Z",
  "evidence_dir": "artifacts/codex_dryrun/...",
  "hashes": {
    "stdout": "sha256",
    "stderr": "sha256",
    "job": "sha256"
  }
}
```

## Rules
- Emit only on failure paths.
- Read existing evidence; do not re-run execution.
- No Plane or token dependency.
- Do not overwrite existing receipts.
