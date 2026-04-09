#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OUTBOX_ROOT="${ROOT}/artifacts/w3_drive/outbox"
SSOT_PATH="${ROOT}/docs/mswea/contracts/plane_pipeline_endpoints_ssot_v1.md"
FORCE=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --outbox-root)
      OUTBOX_ROOT="$2"
      shift 2
      ;;
    --ssot)
      SSOT_PATH="$2"
      shift 2
      ;;
    --force)
      FORCE=1
      shift
      ;;
    *)
      echo "usage: w3_drive_outbox_sender_v1.sh [--outbox-root path] [--ssot path] [--force]" >&2
      exit 1
      ;;
  esac
done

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
for key in ("mac_b_ssh_host","mac_b_ssh_user","mac_b_ssh_port","mac_b_inbox_dir"):
    if key not in data:
        raise SystemExit(f"missing_key:{key}")
print(f"MAC_B_HOST={data['mac_b_ssh_host']}")
print(f"MAC_B_USER={data['mac_b_ssh_user']}")
print(f"MAC_B_PORT={data['mac_b_ssh_port']}")
print(f"MAC_B_INBOX={data['mac_b_inbox_dir']}")
PY
}

eval "$(read_ssot)"

if [[ ! -d "${OUTBOX_ROOT}" ]]; then
  if [[ "${FORCE}" -eq 1 ]]; then
    echo "NOOP=true"
    echo "RESULT=PASS"
    exit 0
  fi
  fail "outbox_missing"
fi

latest_dir="$(ls -dt "${OUTBOX_ROOT}"/* 2>/dev/null | head -n 1 || true)"
if [[ -z "${latest_dir}" ]]; then
  if [[ "${FORCE}" -eq 1 ]]; then
    echo "NOOP=true"
    echo "RESULT=PASS"
    exit 0
  fi
  fail "outbox_empty"
fi

payload="${latest_dir}/writebacks.json"
if [[ ! -f "${payload}" ]]; then
  if [[ "${FORCE}" -eq 1 ]]; then
    echo "NOOP=true"
    echo "RESULT=PASS"
    exit 0
  fi
  fail "writebacks_missing"
fi

count="$(python3 - <<'PY' "${payload}"
import json,sys
data=json.load(open(sys.argv[1]))
print(len(data) if isinstance(data, list) else 0)
PY
)"

if [[ "${count}" == "0" && "${FORCE}" -ne 1 ]]; then
  echo "NOOP=true"
  echo "RESULT=PASS"
  exit 0
fi

ts="$(date -u +%Y%m%dT%H%M%SZ)"
remote_file="w3_drive_writebacks.${ts}.json"
remote_path="${MAC_B_INBOX}/${remote_file}"

scp -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=8 \
  -P "${MAC_B_PORT}" "${payload}" "${MAC_B_USER}@${MAC_B_HOST}:${remote_path}" >/dev/null

remote_sha="$(ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=8 \
  -p "${MAC_B_PORT}" "${MAC_B_USER}@${MAC_B_HOST}" \
  "bash -lc \"(sha256sum '${remote_path}' 2>/dev/null || shasum -a 256 '${remote_path}') | cut -d ' ' -f1\"")"
if [[ -z "${remote_sha}" ]]; then
  fail "remote_sha_missing"
fi

echo "DELIVERY_OK=true"
echo "REMOTE_SHA256=${remote_sha}"
echo "REMOTE_PATH=${remote_path}"
echo "RESULT=PASS"
