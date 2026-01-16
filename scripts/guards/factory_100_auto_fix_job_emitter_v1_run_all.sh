#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-100-IMPL-001"

tmp_factory="$(mktemp -d)"
trap 'rm -rf "${tmp_factory}"' EXIT

fail_dir="${tmp_factory}/decision_outbox/codex_results_fail"
mkdir -p "${fail_dir}"
cat > "${fail_dir}/job-fail.result.json" <<'JSON'
{
  "job_id": "job-fail",
  "task_id": "FACTORY-099",
  "request_id": "REQ-099",
  "intake_status": "FAIL",
  "reason_code": "CODEX_PASTE_REQUEST_FORBIDDEN",
  "scope_lock": ["docs/mswea/contracts/taskcard_renderer_ssot_v1.md"]
}
JSON

python3 scripts/tools/mswea_factory_fix_job_emitter_v1.py --factory-root "${tmp_factory}"

TMP_FACTORY="${tmp_factory}" python3 - <<'PY'
import json
import os
from pathlib import Path

factory_root = Path(os.environ["TMP_FACTORY"])
outbox = factory_root / "decision_inbox" / "codex_jobs"
jobs = sorted(outbox.glob("*.json"))
if len(jobs) != 1:
    raise SystemExit(f"expected 1 job packet, found {len(jobs)}")

payload = json.loads(jobs[0].read_text(encoding="utf-8"))
required = ["schema_version", "job_id", "task_id", "request_id", "status", "input"]
for key in required:
    if key not in payload:
        raise SystemExit(f"missing required field: {key}")
if payload["schema_version"] != "codex_job_packet_v1":
    raise SystemExit("schema_version mismatch")
if payload["status"] != "PENDING":
    raise SystemExit("status must be PENDING")

job_input = payload["input"]
for key in ("mode", "scope_lock", "required_outputs", "fix_instructions"):
    if key not in job_input:
        raise SystemExit(f"missing input field: {key}")
if job_input["reason_code"] != "CODEX_PASTE_REQUEST_FORBIDDEN":
    raise SystemExit("reason_code missing or invalid")
if "rewrite response" not in job_input["fix_instructions"]:
    raise SystemExit("fix_instructions missing required text")
PY

echo "POLICY_FACTORY_100_AUTO_FIX_JOB_EMITTER_V1=PASS"
echo "exit=0"
exit 0
