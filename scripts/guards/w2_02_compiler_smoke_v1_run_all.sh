#!/usr/bin/env bash
# Wave2-02 compiler smoke: compile TaskMap → codex jobs and sanity check outputs.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OUT_DIR="${ROOT}/data/codex_jobs"
COMPILER="${ROOT}/scripts/tools/wave2_taskcard_to_codex_job_compiler_v1.py"

main() {
  local compiler_out
  compiler_out="$(python3 "${COMPILER}")"
  echo "${compiler_out}"

  local taskmap_path
  taskmap_path="$(echo "${compiler_out}" | rg "^USING_TASKMAP=" | tail -n1 | cut -d= -f2-)"
  local tasks_found
  tasks_found="$(echo "${compiler_out}" | rg "^TASKS_FOUND=" | tail -n1 | cut -d= -f2-)"

  [[ -n "${taskmap_path}" ]] || fail "missing USING_TASKMAP output"
  [[ -n "${tasks_found}" ]] || fail "missing TASKS_FOUND output"

  [[ -d "${OUT_DIR}" ]] || fail "missing output dir: ${OUT_DIR}"

  local job_count
  job_count=$(find "${OUT_DIR}" -maxdepth 1 -name '*.job.json' | wc -l | tr -d ' ')
  echo "JOBS_WRITTEN=${job_count}"
  [[ "${job_count}" == "${tasks_found}" ]] || fail "expected ${tasks_found} job files, got ${job_count}"

  python3 - <<PY
import json
from pathlib import Path

out_dir = Path("${OUT_DIR}")
taskmap_path = Path("${taskmap_path}")

payload = json.loads(taskmap_path.read_text(encoding="utf-8"))
tasks = payload.get("tasks")
if not isinstance(tasks, list):
    raise SystemExit("taskmap missing tasks list")

missing = []
for task in tasks:
    task_id = task.get("task_id")
    if not task_id:
        raise SystemExit("task missing task_id")
    if not (out_dir / f"{task_id}.job.json").exists():
        missing.append(task_id)
if missing:
    raise SystemExit(f"missing job files for tasks: {missing}")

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
