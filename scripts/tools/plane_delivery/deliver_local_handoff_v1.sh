#!/usr/bin/env bash
# Deliver taskmap JSON to local handoff outbox (no network).
set -euo pipefail

fail() {
  echo "RESULT=FAIL reason=$1" >&2
  exit 1
}

if [[ $# -ne 1 ]]; then
  echo "usage: bash scripts/tools/plane_delivery/deliver_local_handoff_v1.sh <json_path>"
  exit 1
fi

src_path="$1"
if [[ ! -f "${src_path}" ]]; then
  fail "missing_json"
fi

if [[ ! -s "${src_path}" ]]; then
  fail "empty_json"
fi

python3 -m json.tool "${src_path}" >/dev/null

outbox="${HOME}/plane_import/handoff_outbox"
mkdir -p "${outbox}"

sha="$(shasum -a 256 "${src_path}" | awk '{print $1}')"
short_sha="${sha:0:8}"
base="$(basename "${src_path}" .json)"
ts="$(date -u +%Y%m%d_%H%M%S)"

out_path="${outbox}/${base}.${ts}.${short_sha}.json"
cp "${src_path}" "${out_path}"

out_sha="$(shasum -a 256 "${out_path}" | awk '{print $1}')"
if [[ "${out_sha}" != "${sha}" ]]; then
  fail "sha_mismatch"
fi

echo "DELIVERY_MODE=local_handoff"
echo "OUT_PATH=${out_path}"
echo "OUT_SHA256=${out_sha}"
echo "RESULT=PASS"
