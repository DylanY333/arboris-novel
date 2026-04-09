#!/usr/bin/env bash
# Deliver taskmap JSON from MAC_A to MAC_B inbox with remote sha verification.
set -euo pipefail

SSOT_PATH="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)/docs/mswea/contracts/plane_pipeline_endpoints_ssot_v1.md"

fail() {
  echo "RESULT=FAIL reason=$1"
  exit 1
}

is_numeric() {
  [[ "${1:-}" =~ ^[0-9]+$ ]]
}

read_ssot() {
  python3 - "${SSOT_PATH}" <<'PY'
import json
import re
import sys
from pathlib import Path

ssot = Path(sys.argv[1])
text = ssot.read_text(encoding="utf-8")
match = re.search(r"```json\r?\n(.*?)\r?\n```", text, re.DOTALL)
if not match:
    raise SystemExit("missing_json_fence")
data = json.loads(match.group(1))
keys = [
    "mac_b_ssh_host",
    "mac_b_ssh_user",
    "mac_b_ssh_port",
    "mac_b_inbox_dir",
]
missing = [k for k in keys if k not in data]
if missing:
    raise SystemExit(f"missing_keys:{','.join(missing)}")
print(f"MAC_B_HOST={data['mac_b_ssh_host']}")
print(f"MAC_B_USER={data['mac_b_ssh_user']}")
print(f"MAC_B_PORT={data['mac_b_ssh_port']}")
print(f"MAC_B_INBOX={data['mac_b_inbox_dir']}")
PY
}

ssot_env="$(read_ssot)" || fail "ssot_read_failed"
eval "${ssot_env}"

if [[ $# -ne 1 ]]; then
  echo "usage: bash scripts/tools/plane_delivery/deliver_taskmap_to_macb_v1.sh <json_path>"
  exit 1
fi

SRC_PATH="$1"
if [[ ! -f "${SRC_PATH}" ]]; then
  fail "missing_json"
fi

if [[ ! -s "${SRC_PATH}" ]]; then
  fail "empty_json"
fi

base_name="$(basename "${SRC_PATH}" .json)"
ts="$(date -u +%Y%m%d_%H%M%S)"
remote_file="${base_name}.${ts}.json"
remote_path="${MAC_B_INBOX}/${remote_file}"
remote_path_ssh="${MAC_B_INBOX}/${remote_file}"
ssh_opts=(-o BatchMode=yes -o ConnectTimeout=10)

if ! is_numeric "${MAC_B_PORT:-}"; then
  fail "invalid_numeric:MAC_B_PORT"
fi

scp -P "${MAC_B_PORT}" "${ssh_opts[@]}" "${SRC_PATH}" "${MAC_B_USER}@${MAC_B_HOST}:${remote_path}" >/dev/null

remote_sha="$(ssh -p "${MAC_B_PORT}" "${ssh_opts[@]}" "${MAC_B_USER}@${MAC_B_HOST}" "bash -lc \"(sha256sum '${remote_path_ssh}' 2>/dev/null || shasum -a 256 '${remote_path_ssh}') | cut -d ' ' -f1\"")"
if [[ -z "${remote_sha}" ]]; then
  fail "remote_sha_missing"
fi

local_sha="$(sha256sum "${SRC_PATH}" 2>/dev/null | cut -d ' ' -f1)"
if [[ -z "${local_sha}" ]]; then
  local_sha="$(shasum -a 256 "${SRC_PATH}" | cut -d ' ' -f1)"
fi

if [[ "${local_sha}" != "${remote_sha}" ]]; then
  fail "sha_mismatch"
fi

echo "DELIVERY_OK=true"
echo "REMOTE_SHA256=${remote_sha}"
echo "REMOTE_PATH=${remote_path}"
