#!/usr/bin/env bash
# W3 L3 apply automator: apply patches, run gates, commit, write payloads.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
L2B_ROOT="${ROOT}/artifacts/w3_l2b"
OUT_ROOT="${ROOT}/artifacts/w3_l3"
PLANE_SSOT="${ROOT}/docs/mswea/contracts/plane_pipeline_endpoints_ssot_v1.md"

fail() {
  echo "RESULT=FAIL reason=$1" >&2
  exit 1
}

read_plane_workspace() {
  python3 - "${PLANE_SSOT}" <<'PY'
import json
import re
import sys
from pathlib import Path
text = Path(sys.argv[1]).read_text(encoding="utf-8").replace("\r\n", "\n")
match = re.search(r"```json\n(.*?)\n```", text, re.DOTALL)
if not match:
    raise SystemExit("missing_json_fence")
data = json.loads(match.group(1))
print(data.get("plane_workspace_slug", "novel-system"))
PY
}

PLANE_WORKSPACE="$(read_plane_workspace)"

TASKS_DISCOVERED=0
TASKS_APPLIED=0
COMMITS_CREATED=0
PAYLOADS_WRITTEN=0

mkdir -p "${OUT_ROOT}"

shopt -s nullglob
for patch in "${L2B_ROOT}"/*/*/proposed.patch; do
  TASKS_DISCOVERED=$((TASKS_DISCOVERED + 1))
  l2b_dir="$(cd "$(dirname "${patch}")" && pwd)"
  meta="${l2b_dir}/exec.meta.json"
  if [[ ! -s "${meta}" ]]; then
    continue
  fi

  task_id="$(python3 - <<'PY' "${meta}"
import json,sys
data=json.load(open(sys.argv[1]))
print(data.get("task_id","unknown"))
PY
)"

  ts="$(date -u +%Y%m%dT%H%M%SZ)"
  out_dir="${OUT_ROOT}/${task_id}/${ts}"
  if [[ -d "${out_dir}" ]]; then
    continue
  fi
  mkdir -p "${out_dir}"

  echo "TASK_ID=${task_id}" >> "${out_dir}/apply.stdout.txt"

  if [[ ! -s "${patch}" ]]; then
    echo "RESULT=FAIL reason=empty_patch" > "${out_dir}/result.txt"
    continue
  fi

  branch="task/W3-L3-apply-${task_id}-${ts}"
  git checkout -b "${branch}" >/dev/null

  set +e
  git apply --check "${patch}" >"${out_dir}/apply.stdout.txt" 2>"${out_dir}/apply.stderr.txt"
  apply_check_code=$?
  set -e
  echo "${apply_check_code}" > "${out_dir}/apply.exitcode.txt"
  if [[ ${apply_check_code} -ne 0 ]]; then
    echo "RESULT=FAIL reason=apply_check_failed" > "${out_dir}/result.txt"
    git checkout - >/dev/null
    git branch -D "${branch}" >/dev/null
    continue
  fi

  git apply "${patch}" >>"${out_dir}/apply.stdout.txt" 2>>"${out_dir}/apply.stderr.txt"

  gates_out="${out_dir}/gates.stdout.txt"
  : > "${gates_out}"
  bash scripts/dev/wave2_gates.sh g0 >> "${gates_out}" 2>&1
  bash scripts/dev/wave2_gates.sh g1 >> "${gates_out}" 2>&1
  if [[ "${W3_GATES_FULL:-0}" == "1" ]]; then
    bash scripts/dev/wave2_gates.sh g2 >> "${gates_out}" 2>&1
    bash scripts/dev/wave2_gates.sh g3 >> "${gates_out}" 2>&1
  fi

  git commit -am "w3(l3): apply patch for ${task_id}" >/dev/null
  commit_sha="$(git rev-parse --short HEAD)"
  echo "${commit_sha}" > "${out_dir}/commit_sha.txt"

  payload_path="${out_dir}/payload.json"
  python3 - <<'PY' "${payload_path}" "${task_id}" "${branch}" "${commit_sha}" "${patch}" "${out_dir}" "${PLANE_WORKSPACE}"
import json,sys
payload = {
  "task_id": sys.argv[2],
  "branch": sys.argv[3],
  "commit_sha": sys.argv[4],
  "tag_suggest": "",
  "patch_path": sys.argv[5],
  "evidence_dir": sys.argv[6],
  "router_route": "L3",
  "plane_workspace_slug": sys.argv[7],
  "plane_project": "Factory",
  "match_token": "",
}
with open(sys.argv[1], "w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2, sort_keys=True)
    f.write("\n")
PY

  echo "RESULT=PASS" > "${out_dir}/result.txt"
  TASKS_APPLIED=$((TASKS_APPLIED + 1))
  COMMITS_CREATED=$((COMMITS_CREATED + 1))
  PAYLOADS_WRITTEN=$((PAYLOADS_WRITTEN + 1))

  git checkout - >/dev/null
done
shopt -u nullglob

echo "TASKS_DISCOVERED=${TASKS_DISCOVERED}"
echo "TASKS_APPLIED=${TASKS_APPLIED}"
echo "COMMITS_CREATED=${COMMITS_CREATED}"
echo "PAYLOADS_WRITTEN=${PAYLOADS_WRITTEN}"
echo "RESULT=PASS"
