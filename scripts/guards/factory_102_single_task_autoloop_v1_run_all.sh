#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-102-IMPL-001"

python3 - <<'PY'
import subprocess

allowed = {
    "scripts/tools/mswea_factory_102_single_task_autoloop_v1.py",
    "scripts/tools/mswea_factory_102_fixture_builder_v1.py",
    "scripts/guards/factory_102_single_task_autoloop_v1_run_all.sh",
    "docs/mswea/ops/factory_102_runbook_v1.md",
}

status = subprocess.check_output(["git", "status", "--porcelain"], text=True)
changed = []
for line in status.splitlines():
    if not line:
        continue
    path = line[3:]
    if path:
        changed.append(path)

changed_set = set(changed)
if changed_set != allowed:
    missing = sorted(allowed - changed_set)
    extra = sorted(changed_set - allowed)
    raise SystemExit(
        "scope violation: missing=%s extra=%s" % (missing, extra)
    )

if len(changed_set) != 4:
    raise SystemExit("expected exactly 4 changed files")
PY

rg -n "MAX_RETRY=2" docs/mswea/ops/factory_102_runbook_v1.md >/dev/null

tmp_factory="$(mktemp -d)"
trap 'rm -rf "${tmp_factory}"' EXIT

python3 scripts/tools/mswea_factory_102_single_task_autoloop_v1.py \
  --factory-root "${tmp_factory}"

TMP_FACTORY="${tmp_factory}" python3 - <<'PY'
import json
import os
from pathlib import Path

factory_root = Path(os.environ["TMP_FACTORY"])
fix_dir = factory_root / "decision_inbox" / "codex_fix_jobs"
job_packets = sorted(fix_dir.glob("*.json"))
if len(job_packets) != 1:
    raise SystemExit(f"expected 1 job packet, found {len(job_packets)}")

job_packet = json.loads(job_packets[0].read_text(encoding="utf-8"))
job_id = job_packet.get("job_id")
if not job_id:
    raise SystemExit("job_id missing")

task_id = job_packet.get("task_id")
if task_id != "FACTORY-102":
    raise SystemExit("task_id mismatch")

receipt_path = factory_root / "decision_outbox" / "receipts" / f"{task_id}.receipt.json"
if not receipt_path.exists():
    raise SystemExit("receipt missing")

receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
if receipt.get("status") != "FAIL":
    raise SystemExit("receipt status mismatch")
if receipt.get("reason_code") != "CODEX_PASTE_REQUEST_FORBIDDEN":
    raise SystemExit("receipt reason_code mismatch")

retry_dir = factory_root / "decision_outbox" / "retry" / "codex_jobs"
retry_records = sorted(retry_dir.glob("*.retry.json"))
if len(retry_records) != 2:
    raise SystemExit(f"expected 2 retry records, found {len(retry_records)}")

for record_path in retry_records:
    record = json.loads(record_path.read_text(encoding="utf-8"))
    if record.get("max_retry") != 2:
        raise SystemExit("retry max mismatch")

dead_letter_dir = factory_root / "decision_outbox" / "dead_letter" / "codex_jobs"
dead_letter_path = dead_letter_dir / f"{job_id}.json"
if not dead_letter_path.exists():
    raise SystemExit("dead-letter record missing")

dead_letter = json.loads(dead_letter_path.read_text(encoding="utf-8"))
if dead_letter.get("reason_code") != "CODEX_PASTE_REQUEST_FORBIDDEN":
    raise SystemExit("dead-letter reason_code mismatch")
if dead_letter.get("attempts") != 3:
    raise SystemExit("dead-letter attempts mismatch")
PY

echo "POLICY_FACTORY_102_SINGLE_TASK_AUTOLOOP_V1=PASS"
echo "exit=0"
exit 0
