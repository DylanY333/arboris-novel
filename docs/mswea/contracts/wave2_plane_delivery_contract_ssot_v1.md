# Wave2 Plane Delivery Contract SSOT v1

## Entry Command
- `bash scripts/tools/plane_delivery/deliver_taskmap_to_macb_v1.sh <json_path>`

## Target (Fixed)
- Host: `100.113.180.76`
- User: `dylanyeh`
- Port: `22`
- Inbox: `~/plane_import/inbox/`

## Naming Rule
- Remote filename: `<base>.<UTC_TS>.json`
- Example: `taskmap.20260202_120000.json`

## Verification Rules
- Compute remote SHA256 and echo `REMOTE_SHA256=<sha>`.
- Compute local SHA256 and compare; mismatch MUST fail.

## Failure Handling (Fail-closed)
- Missing or empty JSON: FAIL
- SCP failure: FAIL
- Remote SHA missing or mismatch: FAIL
- Do not print tokens or secrets.
