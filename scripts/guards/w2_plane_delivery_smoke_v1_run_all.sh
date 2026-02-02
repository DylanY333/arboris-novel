#!/usr/bin/env bash
# W2 Plane delivery smoke test.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
DELIVER="${ROOT}/scripts/tools/plane_delivery/deliver_taskmap_to_macb_v1.sh"

fail() {
  echo "RESULT=FAIL reason=$1"
  exit 1
}

TMP_JSON="$(mktemp)"
cat <<'EOF' > "${TMP_JSON}"
{
  "workspace_slug": "wave2",
  "phase": 2,
  "tasks": [
    {"task_id": "W2-DELIVERY-SMOKE", "title": "Plane delivery smoke"}
  ]
}
EOF

out="$(bash "${DELIVER}" "${TMP_JSON}" || true)"

if ! echo "${out}" | rg -q "DELIVERY_OK=true"; then
  echo "${out}"
  fail "delivery_failed"
fi
if ! echo "${out}" | rg -q "REMOTE_SHA256="; then
  echo "${out}"
  fail "missing_remote_sha"
fi
if ! echo "${out}" | rg -q "REMOTE_PATH="; then
  echo "${out}"
  fail "missing_remote_path"
fi

echo "${out}"
echo "RESULT=PASS"
