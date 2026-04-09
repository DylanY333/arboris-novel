#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SENDER="${ROOT}/scripts/tools/w3_drive_outbox_sender_v1.sh"
SSOT="${ROOT}/docs/mswea/contracts/plane_pipeline_endpoints_ssot_v1.md"

fail() {
  echo "RESULT=FAIL reason=$1" >&2
  exit 1
}

if [[ -n "$(git -C "${ROOT}" status --porcelain)" ]]; then
  fail "repo_dirty_before"
fi

tmp_root="$(mktemp -d)"
case1="${tmp_root}/case1"
case2="${tmp_root}/case2"
mkdir -p "${case1}/00000000T000000Z" "${case2}/00000000T000000Z"

cat > "${case1}/00000000T000000Z/writebacks.json" <<'JSON'
[]
JSON

cat > "${case2}/00000000T000000Z/writebacks.json" <<'JSON'
[
  { "task_id": "W3-SMOKE", "plane_wid": "", "target_state_name": "Spec Ready", "route": "L2B", "comment": "smoke" }
]
JSON

out1="$("${SENDER}" --outbox-root "${case1}" --ssot "${SSOT}")"
echo "${out1}"
if ! echo "${out1}" | rg -q "NOOP=true"; then
  fail "case1_noop_missing"
fi
if ! echo "${out1}" | rg -q "RESULT=PASS"; then
  fail "case1_missing_pass"
fi

out2="$("${SENDER}" --outbox-root "${case2}" --ssot "${SSOT}")"
echo "${out2}"
if ! echo "${out2}" | rg -q "DELIVERY_OK=true"; then
  fail "case2_delivery_missing"
fi
if ! echo "${out2}" | rg -q "REMOTE_SHA256="; then
  fail "case2_sha_missing"
fi
if ! echo "${out2}" | rg -q "RESULT=PASS"; then
  fail "case2_missing_pass"
fi

rm -rf "${tmp_root}"

if [[ -n "$(git -C "${ROOT}" status --porcelain)" ]]; then
  fail "repo_dirty_after"
fi

echo "RESULT=PASS"
