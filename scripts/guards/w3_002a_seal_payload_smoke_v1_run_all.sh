#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
test -x scripts/tools/w3_seal_payload_emit_and_deliver_v1.sh
OUTPUT="$(W3_SEAL_DRYRUN=1 bash scripts/tools/w3_seal_payload_emit_and_deliver_v1.sh "W3-PROMPT-TEMPLATE-SSOT-001")"
echo "${OUTPUT}" | rg -q "LOCAL_JSON="
echo "${OUTPUT}" | rg -q "LOCAL_SHA256="
echo "${OUTPUT}" | rg -q "DRYRUN=true"
echo "${OUTPUT}" | rg -q "RESULT=PASS"
echo "RESULT=PASS"
