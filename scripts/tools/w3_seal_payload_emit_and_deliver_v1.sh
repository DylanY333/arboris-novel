#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

TASK_ID="${1:-${TASK_ID:-}}"
COMMIT_SHA="${COMMIT_SHA:-}"
TAG_NAME="${TAG_NAME:-w3-prompt-template-ssot-v1}"
SSOT_FILE="${SSOT_FILE:-docs/mswea/contracts/w3_prompt_template_ssot_v1.md}"
GUARD_PATH="${GUARD_PATH:-scripts/guards/w3_prompt_template_ssot_001_v1_run_all.sh}"
GUARD_CMD="bash ${GUARD_PATH}"
DRYRUN="${W3_SEAL_DRYRUN:-0}"

cd "${REPO_ROOT}"

if [[ -z "${TASK_ID}" ]]; then
  echo "RESULT=FAIL reason=missing_task_id"
  exit 2
fi

if [[ -z "${COMMIT_SHA}" ]]; then
  COMMIT_SHA="$(git rev-parse --short HEAD 2>/dev/null || true)"
fi
if [[ -z "${COMMIT_SHA}" ]]; then
  echo "RESULT=FAIL reason=missing_commit_sha"
  exit 2
fi

# 1) guard must PASS
bash "${GUARD_PATH}" | tail -n 60
# we require RESULT=PASS somewhere
if ! bash "${GUARD_PATH}" | rg -q "RESULT=PASS"; then
  echo "RESULT=FAIL reason=guard_not_pass"
  exit 3
fi

# 2) build payload
TS="$(date -u '+%Y%m%dT%H%M%SZ')"
OUTDIR="${REPO_ROOT}/artifacts/w3_seal_writebacks"
mkdir -p "${OUTDIR}"
LOCAL_JSON="${OUTDIR}/w3_seal_writebacks.${TASK_ID}.${TS}.json"

cat > "${LOCAL_JSON}" <<JSON
[
  {
    "task_id": "${TASK_ID}",
    "comment": "SSOT_FILE=${SSOT_FILE}\nCOMMIT=${COMMIT_SHA}\nTAG=${TAG_NAME}\nGUARD=${GUARD_CMD} RESULT=PASS",
    "state_target_name": "Done (Sealed)"
  }
]
JSON

python3 -m json.tool "${LOCAL_JSON}" >/dev/null
LOCAL_SHA="$(shasum -a 256 "${LOCAL_JSON}" | awk '{print $1}')"
echo "LOCAL_JSON=${LOCAL_JSON}"
echo "LOCAL_SHA256=${LOCAL_SHA}"

if [[ "${DRYRUN}" == "1" ]]; then
  echo "DRYRUN=true"
  echo "RESULT=PASS"
  exit 0
fi

# 3) deliver via existing delivery script
DELIVER_SCRIPT="${REPO_ROOT}/scripts/tools/plane_delivery/deliver_taskmap_to_macb_v1.sh"
if [[ ! -x "${DELIVER_SCRIPT}" ]]; then
  echo "RESULT=FAIL reason=deliver_script_missing"
  exit 4
fi

bash "${DELIVER_SCRIPT}" "${LOCAL_JSON}"
echo "RESULT=PASS delivered=true"
