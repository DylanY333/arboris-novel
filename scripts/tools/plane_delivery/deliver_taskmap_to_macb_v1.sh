#!/usr/bin/env bash
# Deliver taskmap JSON from MAC_A to MAC_B inbox with remote sha verification.
set -euo pipefail

MAC_B_HOST="100.113.180.76"
MAC_B_USER="dylanyeh"
MAC_B_PORT="22"
MAC_B_INBOX="~/plane_import/inbox"

fail() {
  echo "RESULT=FAIL reason=$1"
  exit 1
}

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
remote_path_ssh="${HOME}/plane_import/inbox/${remote_file}"

scp -P "${MAC_B_PORT}" "${SRC_PATH}" "${MAC_B_USER}@${MAC_B_HOST}:${remote_path}" >/dev/null

remote_sha="$(ssh -p "${MAC_B_PORT}" "${MAC_B_USER}@${MAC_B_HOST}" "bash -lc \"(sha256sum '${remote_path_ssh}' 2>/dev/null || shasum -a 256 '${remote_path_ssh}') | cut -d ' ' -f1\"")"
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
