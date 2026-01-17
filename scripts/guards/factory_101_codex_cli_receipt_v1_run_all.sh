#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-101-IMPL-001"

repo_root="$(pwd)"

# Ignore workspace pollution under data/snapshots/ when counting changes.
status_lines="$(git -C "${repo_root}" status --porcelain)"
ignored_path="data/snapshots/"
ignored_lines="$(printf '%s\n' "${status_lines}" | rg -n "^\\?\\? ${ignored_path}" || true)"
ignored_count="$(printf '%s\n' "${ignored_lines}" | sed '/^$/d' | wc -l | tr -d ' ')"
filtered_lines="$(printf '%s\n' "${status_lines}" | rg -n "^\\?\\? ${ignored_path}" -v || true)"
changed_count="$(printf '%s\n' "${filtered_lines}" | sed '/^$/d' | wc -l | tr -d ' ')"
echo "IGNORED_PATH=${ignored_path}"
echo "IGNORED_COUNT=${ignored_count}"
echo "CHANGED_COUNT_STRICT=${changed_count}"
if [[ "${changed_count}" -ne 4 ]]; then
  echo "RESULT=FAIL"
  exit 1
fi

# Minimal job packet + result payload, then receipt write and validation.

tmp_factory="$(mktemp -d)"
trap 'rm -rf "${tmp_factory}"' EXIT

job_id="job-101"
job_packet_path="${tmp_factory}/decision_inbox/codex_fix_jobs/${job_id}.json"
mkdir -p "$(dirname "${job_packet_path}")"
cat > "${job_packet_path}" <<'JSON'
{
  "schema_version": "codex_job_packet_v1",
  "job_id": "job-101",
  "task_id": "FACTORY-101",
  "request_id": "REQ-101",
  "status": "RUNNING",
  "input": {
    "mode": "TASKCARD_EXEC_IMPL",
    "scope_lock": ["docs/mswea/contracts/codex_job_packet_ssot_v1.md"],
    "required_outputs": ["changes.cached.patch", "evidence.stdout", "status.json", "handoff.json"]
  }
}
JSON

result_path="${tmp_factory}/result.json"
cat > "${result_path}" <<'JSON'
{
  "status": "DONE",
  "exit_code": 0,
  "started_at": "2025-01-15T12:30:00Z",
  "finished_at": "2025-01-15T12:31:00Z",
  "artifacts": {
    "stdout": "artifacts/codex_jobs/job-101/stdout.txt",
    "patch": "artifacts/codex_jobs/job-101/patch.diff"
  }
}
JSON

python3 scripts/tools/mswea_factory_codex_receipt_writer_v1.py \
  --factory-root "${tmp_factory}" \
  --job-packet "${job_packet_path}" \
  --result-json "${result_path}"

receipt_path="${tmp_factory}/decision_outbox/receipts/FACTORY-101.receipt.json"
if [ ! -f "${receipt_path}" ]; then
  echo "missing receipt: ${receipt_path}"
  exit 1
fi

RECEIPT_PATH="${receipt_path}" python3 - <<'PY'
import json
import os
from pathlib import Path

receipt_path = Path(os.environ["RECEIPT_PATH"])
payload = json.loads(receipt_path.read_text(encoding="utf-8"))

required = [
    "schema_version",
    "job_id",
    "task_id",
    "request_id",
    "status",
    "exit_code",
    "started_at",
    "finished_at",
    "artifacts",
    "retry",
    "dead_letter",
]
for key in required:
    if key not in payload:
        raise SystemExit(f"missing receipt field: {key}")

if payload["schema_version"] != "codex_cli_receipt_v1":
    raise SystemExit("schema_version mismatch")
if payload["status"] != "DONE":
    raise SystemExit("status mismatch")
if payload["exit_code"] != 0:
    raise SystemExit("exit_code mismatch")
if payload["started_at"] != "2025-01-15T12:30:00Z":
    raise SystemExit("started_at mismatch")
if payload["finished_at"] != "2025-01-15T12:31:00Z":
    raise SystemExit("finished_at mismatch")

artifacts = payload["artifacts"]
if artifacts.get("stdout") != "artifacts/codex_jobs/job-101/stdout.txt":
    raise SystemExit("stdout pointer mismatch")
if artifacts.get("patch") != "artifacts/codex_jobs/job-101/patch.diff":
    raise SystemExit("patch pointer mismatch")
PY

# Confirm atomic write strategy is coded and no tmp artifacts remain.
rg -n "\.tmp\." scripts/tools/mswea_factory_codex_receipt_writer_v1.py >/dev/null
rg -n "os\.replace" scripts/tools/mswea_factory_codex_receipt_writer_v1.py >/dev/null

if rg --files -g "*.tmp*" "${tmp_factory}/decision_outbox/receipts" | rg -q .; then
  echo "tmp file remains under receipts"
  exit 1
fi

echo "POLICY_FACTORY_101_CODEX_CLI_RECEIPT_V1=PASS"
echo "exit=0"
exit 0
