# W3 Ops Alert MAC_A Contract SSOT v1

Purpose
- Emit structured alert reports on MAC_A from W3 loop stdout/stderr markers.
- Persist machine-readable evidence under artifacts without secrets.

Inputs
- STDIN: W3 loop output (one round), containing markers such as:
  - ROUND_START / ROUND_END
  - MODE
  - PULLER_RESULT / PULL_TASKS_FOUND
  - GENERATOR_RESULT / L2B_CREATED
  - L3_RESULT / L3_COMMITS
  - L4_RESULT / L4_WRITEBACKS_OK
  - DRIVE_SENDER_RESULT / DRIVE_DELIVERY_OK
  - RESULT=FAIL reason=... (optional)
  - error lines (e.g., ssh permission errors)

Outputs
- Directory: artifacts/w3_alerts/mac_a/<UTC_TS>/
- alert.json schema (fixed fields):
  {
    "ts_utc": "YYYYMMDDTHHMMSSZ",
    "round_start": "...",
    "round_end": "...",
    "mode": "auto|drain|",
    "overall": "OK|DEGRADED",
    "signals": {
      "puller_result": "PASS|FAIL|",
      "pull_tasks_found": 0,
      "generator_result": "PASS|FAIL|",
      "l2b_created": 0,
      "l3_result": "PASS|FAIL|",
      "l3_commits": 0,
      "l4_result": "PASS|FAIL|",
      "l4_writebacks_ok": 0,
      "drive_sender_result": "PASS|FAIL|NOOP|",
      "drive_delivery_ok": true
    },
    "reasons": ["..."],
    "raw_tail_path": "artifacts/w3_alerts/mac_a/<UTC_TS>/raw_tail.txt"
  }
- raw_tail.txt: last 200 lines of input for audit.

Degraded rules (write once, strict)
- overall=DEGRADED if any of:
  - any stage *_RESULT=FAIL
  - DRIVE_DELIVERY_OK=false
  - ssh permission-related error lines detected
- Otherwise overall=OK.

Security
- Never include tokens or secrets in outputs.
- Only write under artifacts/.
