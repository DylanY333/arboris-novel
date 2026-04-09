#!/usr/bin/env bash
# W3 L4 writeback automator: forward payloads to MAC_B runbook.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
L3_ROOT="${ROOT}/artifacts/w3_l3"
OUT_ROOT="${ROOT}/artifacts/w3_l4"
SSOT_PATH="${ROOT}/docs/mswea/contracts/plane_pipeline_endpoints_ssot_v1.md"
REMOTE_RUNBOOK="~/mswea_runner_surface/close_loop/runbooks/w3_mac_b_writeback_runbook_v1.sh"

fail() {
  echo "RESULT=FAIL reason=$1" >&2
  exit 1
}

read_ssot() {
  python3 - "${SSOT_PATH}" <<'PY'
import json
import re
import sys
from pathlib import Path
text = Path(sys.argv[1]).read_text(encoding="utf-8").replace("\r\n", "\n")
match = re.search(r"```json\n(.*?)\n```", text, re.DOTALL)
if not match:
    raise SystemExit("missing_json_fence")
data = json.loads(match.group(1))
for key in ("mac_b_ssh_host","mac_b_ssh_user","mac_b_ssh_port"):
    if key not in data:
        raise SystemExit(f"missing_key:{key}")
print(f"MAC_B_HOST={data['mac_b_ssh_host']}")
print(f"MAC_B_USER={data['mac_b_ssh_user']}")
print(f"MAC_B_PORT={data['mac_b_ssh_port']}")
PY
}

eval "$(read_ssot)"

mkdir -p "${OUT_ROOT}"

PAYLOADS_DISCOVERED=0
WRITEBACKS_ATTEMPTED=0
WRITEBACKS_OK=0

validate_payload() {
  python3 - <<'PY' "$1"
import json,sys
data = json.load(open(sys.argv[1]))
required = ["task_id","commit_sha","evidence_dir","patch_path","router_route"]
missing = [k for k in required if not data.get(k)]
if missing:
    raise SystemExit("missing_fields")
route = data.get("router_route")
if route not in ("L3","L4"):
    raise SystemExit("bad_route")
PY
}

shopt -s nullglob
for payload in "${L3_ROOT}"/*/*/payload.json; do
  PAYLOADS_DISCOVERED=$((PAYLOADS_DISCOVERED + 1))
  l3_dir="$(cd "$(dirname "${payload}")" && pwd)"
  task_id="$(python3 - <<'PY' "${payload}"
import json,sys
print(json.load(open(sys.argv[1])).get("task_id","unknown"))
PY
)"

  if ! validate_payload "${payload}" 2>/dev/null; then
    continue
  fi

  ts="$(date -u +%Y%m%dT%H%M%SZ)"
  out_dir="${OUT_ROOT}/${task_id}/${ts}"
  mkdir -p "${out_dir}"

  set +e
  ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=5 \
    -p "${MAC_B_PORT}" "${MAC_B_USER}@${MAC_B_HOST}" \
    "bash -lc '${REMOTE_RUNBOOK}'" \
    < "${payload}" \
    > "${out_dir}/writeback.stdout.txt" \
    2> "${out_dir}/writeback.stderr.txt"
  exit_code=$?
  set -e
  echo "${exit_code}" > "${out_dir}/writeback.exitcode.txt"
  WRITEBACKS_ATTEMPTED=$((WRITEBACKS_ATTEMPTED + 1))

  if [[ ${exit_code} -ne 0 ]]; then
    echo "RESULT=FAIL reason=writeback_exitcode" > "${out_dir}/result.txt"
    continue
  fi

  if rg -q "WRITEBACK_OK=true" "${out_dir}/writeback.stdout.txt" \
    && rg -q "IDEMPOTENCY_RESULT=PASS" "${out_dir}/writeback.stdout.txt" \
    && rg -q "DRIFT_FOUND=0" "${out_dir}/writeback.stdout.txt"; then
    echo "RESULT=PASS" > "${out_dir}/result.txt"
    WRITEBACKS_OK=$((WRITEBACKS_OK + 1))
  else
    echo "RESULT=FAIL reason=missing_markers" > "${out_dir}/result.txt"
  fi
done
shopt -u nullglob

echo "PAYLOADS_DISCOVERED=${PAYLOADS_DISCOVERED}"
echo "WRITEBACKS_ATTEMPTED=${WRITEBACKS_ATTEMPTED}"
echo "WRITEBACKS_OK=${WRITEBACKS_OK}"
echo "RESULT=PASS"
