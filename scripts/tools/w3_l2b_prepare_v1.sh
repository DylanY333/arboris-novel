#!/usr/bin/env bash
# W3 L2B prepare entrypoint: create prompt/meta for a single task.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

fail() {
  local reason="$1"
  local code="${2:-1}"
  echo "RESULT=FAIL reason=${reason}" >&2
  exit "${code}"
}

TASK_ID="${TASK_ID:-${1:-}}"
if [[ -z "${TASK_ID}" ]]; then
  fail "missing_task_id"
fi

PLANE_WID="${PLANE_WID:-}"
STATE_NAME="${STATE_NAME:-}"
LABELS="${LABELS:-}"
TARGET_FILE="${TARGET_FILE:-}"

if [[ -z "${TARGET_FILE}" ]]; then
  TARGET_FILE="docs/UPGRADE.md"
fi

candidates=()
while IFS= read -r line; do
  [[ -n "${line}" ]] || continue
  candidates+=("${line}")
done < <(
  find "${ROOT}/scripts/tools" -maxdepth 2 -type f \
    \( -name "w3_*l2b*_*v1*.sh" -o -name "w3_*l2b*_*v1*.py" \) \
    | sort
)

selected=""
if [[ -f "${ROOT}/scripts/tools/w3_l2b_input_generator_v1.py" ]]; then
  selected="${ROOT}/scripts/tools/w3_l2b_input_generator_v1.py"
elif [[ -f "${ROOT}/scripts/tools/w3_l2b_confirm_and_run_v1.sh" ]]; then
  selected="${ROOT}/scripts/tools/w3_l2b_confirm_and_run_v1.sh"
else
  for cand in "${candidates[@]}"; do
    base="$(basename "${cand}")"
    case "${base}" in
      *prepare*|*generator*)
        selected="${cand}"
        break
        ;;
    esac
  done
fi

if [[ -z "${selected}" ]]; then
  fail "l2b_generator_not_found" 2
fi

ts="$(date -u +"%Y%m%dT%H%M%SZ")"
out_dir="${ROOT}/artifacts/w3_l2b/${TASK_ID}/${ts}"
mkdir -p "${out_dir}"

prompt_path="${out_dir}/prompt.txt"
meta_path="${out_dir}/meta.json"

renderer="${ROOT}/scripts/tools/w3_l2b_prompt_render_v1.py"
if [[ ! -f "${renderer}" ]]; then
  fail "prompt_renderer_missing"
fi

if ! python3 "${renderer}" \
  --task-id "${TASK_ID}" \
  --plane-wid "${PLANE_WID}" \
  --state "${STATE_NAME}" \
  --labels "${LABELS}" \
  --target-file "${TARGET_FILE}" \
  --out "${prompt_path}"; then
  fail "prompt_render_failed"
fi

python3 - <<'PY' "${meta_path}" "${TASK_ID}" "${PLANE_WID}" "${STATE_NAME}" "${LABELS}" "${TARGET_FILE}"
import json
import sys
from datetime import datetime, timezone

meta_path, task_id, plane_wid, state_name, labels_raw, target_file = sys.argv[1:7]
labels = []
if labels_raw:
    raw = labels_raw.strip()
    if raw.startswith("["):
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, list):
                labels = [str(item) for item in parsed]
            else:
                labels = [str(parsed)]
        except json.JSONDecodeError:
            labels = [part.strip() for part in raw.split(",") if part.strip()]
    else:
        labels = [part.strip() for part in raw.split(",") if part.strip()]

payload = {
    "task_id": task_id,
    "plane_wid": plane_wid,
    "state_name": state_name,
    "labels": labels,
    "target_file": target_file,
    "created_at_utc": datetime.now(timezone.utc).isoformat(),
}
with open(meta_path, "w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2, sort_keys=True)
    f.write("\n")
PY

echo "L2B_PREP_OK=true"
echo "L2B_DIR=${out_dir}"
echo "PROMPT_PATH=${prompt_path}"
echo "META_PATH=${meta_path}"
echo "RESULT=PASS"
