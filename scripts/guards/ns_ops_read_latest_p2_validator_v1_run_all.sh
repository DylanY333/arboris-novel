#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"

TASK_ID="NS-OPS-GUARD-ReadLatest-P2-Validator-Impl-v1"
VALIDATOR="scripts/tools/read_latest_p2_validator_v1.py"
SSOT_CONTRACT="openspec/contract/read_latest_p2_contract_v1.md"
SSOT_VALIDATOR="openspec/validators/read_latest_p2_validator_v1.md"

fail() {
  echo "FAIL: $*" >&2
  exit 1
}

echo "=== ${TASK_ID} | RUN_ALL ==="
echo "root=${ROOT_DIR}"
echo "SSOT_CONTRACT=${SSOT_CONTRACT}"
echo "SSOT_VALIDATOR=${SSOT_VALIDATOR}"

echo
echo "=== EVD-0 workspace status (porcelain) ==="
git status --porcelain || true

echo
echo "=== EVD-1 validator scan ==="
[[ -f "$VALIDATOR" ]] || fail "missing validator: $VALIDATOR"
[[ -f "$SSOT_CONTRACT" ]] || fail "missing contract: $SSOT_CONTRACT"
[[ -f "$SSOT_VALIDATOR" ]] || fail "missing validator spec: $SSOT_VALIDATOR"
python3 "$VALIDATOR" --root "$ROOT_DIR" --validator-spec "$SSOT_VALIDATOR"

exit 0
