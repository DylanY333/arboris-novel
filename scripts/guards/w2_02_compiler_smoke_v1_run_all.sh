#!/usr/bin/env bash
# Wave2-02 compiler smoke: compile TaskMap → codex jobs and sanity check outputs.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OUT_DIR="${ROOT}/data/codex_jobs"
COMPILER="${ROOT}/scripts/tools/wave2_taskcard_to_codex_job_compiler_v1.py"

main() {
  python3 "${COMPILER}"

  [[ -d "${OUT_DIR}" ]] || fail "missing output dir: ${OUT_DIR}"

  local expected_ids=("W2-01" "W2-02" "W2-03" "W2-04" "W2-05" "W2-06" "W2-07" "W2-08")
  for tid in "${expected_ids[@]}"; do
    [[ -f "${OUT_DIR}/${tid}.job.json" ]] || fail "missing job file for ${tid}"
  done

  local job_count
  job_count=$(find "${OUT_DIR}" -maxdepth 1 -name '*.job.json' | wc -l | tr -d ' ')
  echo "JOBS_WRITTEN=${job_count}"
  [[ "${job_count}" == "8" ]] || fail "expected 8 job files, got ${job_count}"

  python3 - <<'PY'
import json
from pathlib import Path

out_dir = Path("${OUT_DIR}")
gates_required = {
    "G0": "bash scripts/dev/wave2_gates.sh g0",
    "G1": "bash scripts/dev/wave2_gates.sh g1",
    "G2": "bash scripts/dev/wave2_gates.sh g2",
    "G3": "bash scripts/dev/wave2_gates.sh g3",
}

for job_file in sorted(out_dir.glob("*.job.json")):
    data = json.loads(job_file.read_text())
    gates = data.get("gates_v1", {}).get("commands", {})
    missing = [k for k, v in gates_required.items() if gates.get(k) != v]
    if missing:
        raise SystemExit(f"{job_file.name}: missing/incorrect gate commands: {missing}")
    order = data.get("gates_v1", {}).get("order")
    if order != ["G0", "G1", "G2", "G3"]:
        raise SystemExit(f"{job_file.name}: gate order mismatch: {order}")
print("GATES_OK=1")
PY

  echo "RESULT=PASS"
}

fail() {
  echo "RESULT=FAIL: $1" >&2
  exit 1
}

main "$@"
