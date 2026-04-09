#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SSOT_PATH="${ROOT}/docs/mswea/contracts/plane_pipeline_endpoints_ssot_v1.md"
OUT_DIR="${ROOT}/artifacts/w3_queue/spec_only"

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

remote_latest="$(ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=8 \
  -p "${MAC_B_PORT}" "${MAC_B_USER}@${MAC_B_HOST}" \
  "bash -lc 'ls -t ~/plane_import/outbox/w3_spec_ready_queue.*.json 2>/dev/null | head -n 1'")"

if [[ -z "${remote_latest}" ]]; then
  echo "REMOTE_QUEUE_FOUND=false"
  echo "TASKS_IMPORTED=0"
  echo "RESULT=PASS"
  exit 0
fi

mkdir -p "${OUT_DIR}"
ts="$(date -u +%Y%m%dT%H%M%SZ)"
local_path="${OUT_DIR}/w3_spec_ready_queue.${ts}.json"

scp -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=8 \
  -P "${MAC_B_PORT}" "${MAC_B_USER}@${MAC_B_HOST}:${remote_latest}" "${local_path}" >/dev/null

python3 - <<'PY' "${local_path}"
import json,sys
path = sys.argv[1]
data = json.load(open(path))
if not isinstance(data, list):
    raise SystemExit("not_array")
for item in data:
    if not item.get("plane_wid"):
        raise SystemExit("missing_plane_wid")
    if not item.get("router_route"):
        item["router_route"] = "Spec-only"
json.dump(data, open(path,"w"), indent=2, sort_keys=True)
PY

count="$(python3 - <<'PY' "${local_path}"
import json,sys
data=json.load(open(sys.argv[1]))
print(len(data) if isinstance(data, list) else 0)
PY
)"

echo "REMOTE_QUEUE_PATH=${remote_latest}"
echo "LOCAL_QUEUE_PATH=${local_path}"
echo "REMOTE_QUEUE_FOUND=true"
echo "LOCAL_QUEUE_WRITTEN=true"
echo "TASKS_IMPORTED=${count}"
echo "RESULT=PASS"
