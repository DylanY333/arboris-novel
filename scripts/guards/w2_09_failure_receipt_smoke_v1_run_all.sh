#!/usr/bin/env bash
# W2-09 Failure receipt smoke test.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
EMITTER="${ROOT}/scripts/tools/failure_receipts/w2_failure_receipt_emitter_v1.py"
TS="$(date -u +%Y%m%d_%H%M%S)"
EVIDENCE_DIR="${ROOT}/artifacts/codex_dryrun/W2-09/${TS}"

fail() {
  echo "RESULT=FAIL reason=$1"
  exit 1
}

mkdir -p "${EVIDENCE_DIR}"
sleep 1
cat <<'EOF' > "${EVIDENCE_DIR}/exec.stdout.txt"
synthetic stdout
EOF
cat <<'EOF' > "${EVIDENCE_DIR}/exec.stderr.txt"
synthetic stderr
EOF
cat <<'EOF' > "${EVIDENCE_DIR}/exec.exitcode.txt"
1
EOF
cat <<'EOF' > "${EVIDENCE_DIR}/job.json"
{"task_id":"W2-09"}
EOF

emitter_out="$(python3 "${EMITTER}" --evidence-dir "${EVIDENCE_DIR}" --task-id "W2-09" --failure-code "compile_error" --gate "G1" --reason "synthetic_failure" || true)"
receipt_dir="$(echo "${emitter_out}" | rg -o "^RECEIPT_DIR=.*" | head -n 1 | sed 's/^RECEIPT_DIR=//')"

if [[ -z "${receipt_dir}" ]]; then
  echo "${emitter_out}"
  fail "missing_receipt_dir"
fi

required=("failure.json" "gate.txt" "reason.txt" "stdout.txt" "stderr.txt" "job.json")
for f in "${required[@]}"; do
  if [[ ! -f "${receipt_dir}/${f}" ]]; then
    fail "missing_${f}"
  fi
done

python3 - <<PY "${receipt_dir}" || exit 1
import json
import sys
from pathlib import Path
receipt = Path(sys.argv[1]) / "failure.json"
data = json.loads(receipt.read_text(encoding="utf-8"))
required = {"task_id","failure_code","gate","timestamp_utc","evidence_dir","hashes"}
missing = sorted(required - set(data.keys()))
if missing:
    print("missing_fields:" + ",".join(missing))
    raise SystemExit(1)
for key in ("stdout","stderr","job"):
    if key not in data.get("hashes", {}):
        print("missing_hash:" + key)
        raise SystemExit(1)
PY

if ! echo "${emitter_out}" | rg -q "RESULT=PASS"; then
  echo "${emitter_out}"
  fail "emitter_failed"
fi

echo "RESULT=PASS"
