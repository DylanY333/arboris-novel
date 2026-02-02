#!/usr/bin/env bash
# Plane pipeline healthcheck: verify SSOT and MAC_B inbox/log paths exist.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SSOT_PATH="${ROOT}/docs/mswea/contracts/plane_pipeline_endpoints_ssot_v1.md"

fail() {
  echo "RESULT=FAIL reason=$1" >&2
  exit 1
}

if [[ ! -f "${SSOT_PATH}" ]]; then
  fail "missing_ssot"
fi

read_ssot() {
  python3 - "${SSOT_PATH}" <<'PY'
import json
import re
import sys
from pathlib import Path

ssot = Path(sys.argv[1])
text = ssot.read_text(encoding="utf-8")
match = re.search(r"```json\n(.*?)\n```", text, re.DOTALL)
if not match:
    raise SystemExit("missing_json_fence")

data = json.loads(match.group(1))
keys = [
    "mac_b_ssh_host",
    "mac_b_ssh_user",
    "mac_b_ssh_port",
    "mac_b_inbox_dir",
    "mac_b_logs",
]
missing = [k for k in keys if k not in data]
if missing:
    raise SystemExit(f"missing_keys:{','.join(missing)}")

print("SSOT_PARSE=OK")
print(f"MAC_B_HOST={data['mac_b_ssh_host']}")
print(f"MAC_B_USER={data['mac_b_ssh_user']}")
print(f"MAC_B_PORT={data['mac_b_ssh_port']}")
print(f"MAC_B_INBOX={data['mac_b_inbox_dir']}")
print(f"MAC_B_LOGS={data['mac_b_logs']}")
PY
}

ssot_out="$(read_ssot)"
echo "${ssot_out}"

MAC_B_HOST="$(echo "${ssot_out}" | rg "^MAC_B_HOST=" | tail -n1 | cut -d= -f2-)"
MAC_B_USER="$(echo "${ssot_out}" | rg "^MAC_B_USER=" | tail -n1 | cut -d= -f2-)"
MAC_B_PORT="$(echo "${ssot_out}" | rg "^MAC_B_PORT=" | tail -n1 | cut -d= -f2-)"
MAC_B_INBOX="$(echo "${ssot_out}" | rg "^MAC_B_INBOX=" | tail -n1 | cut -d= -f2-)"
MAC_B_LOGS="$(echo "${ssot_out}" | rg "^MAC_B_LOGS=" | tail -n1 | cut -d= -f2-)"

if [[ -z "${MAC_B_HOST}" || -z "${MAC_B_USER}" || -z "${MAC_B_PORT}" || -z "${MAC_B_INBOX}" || -z "${MAC_B_LOGS}" ]]; then
  fail "ssot_parse_incomplete"
fi

if [[ "${MAC_B_INBOX}" == "~/"* ]]; then
  REMOTE_INBOX_TAIL="${MAC_B_INBOX:2}"
  REMOTE_INBOX_EXPR="\$HOME/${REMOTE_INBOX_TAIL}"
else
  REMOTE_INBOX_EXPR="${MAC_B_INBOX}"
fi

if [[ "${MAC_B_LOGS}" == "~/"* ]]; then
  REMOTE_LOG_TAIL="${MAC_B_LOGS:2}"
  REMOTE_LOG_EXPR="\$HOME/${REMOTE_LOG_TAIL}"
else
  REMOTE_LOG_EXPR="${MAC_B_LOGS}"
fi

set +e
ssh_out="$(ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=5 -p "${MAC_B_PORT}" "${MAC_B_USER}@${MAC_B_HOST}" \
  "bash -lc 'inbox=\"${REMOTE_INBOX_EXPR}\"; log=\"${REMOTE_LOG_EXPR}\"; echo REMOTE_INBOX=\"\$inbox\"; echo REMOTE_LOG=\"\$log\"; ok=1; if [[ ! -d \"\$inbox\" ]]; then echo MISSING_INBOX=1; ok=0; fi; base_dir=\"\$(dirname \"\$inbox\")\"; if [[ ! -d \"\$base_dir/processed\" ]]; then echo MISSING_PROCESSED=1; ok=0; fi; if [[ ! -d \"\$base_dir/failed\" ]]; then echo MISSING_FAILED=1; ok=0; fi; if [[ ! -f \"\$log\" ]]; then echo MISSING_LOG=1; ok=0; fi; if [[ \"\$ok\" -ne 1 ]]; then exit 1; fi; echo REMOTE_CHECKS_OK=1'" \
  2>&1)"
ssh_code=$?
set -e

if [[ ${ssh_code} -ne 0 ]]; then
  echo "SSH_CHECK_FAIL=true"
  echo "${ssh_out}"
  fail "ssh_check_failed"
fi

echo "RESULT=PASS"
