#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

REGISTRY="docs/mswea/contracts/codex_cli_capability_registry_ssot_v1.md"
DECOMMISSION="docs/mswea/contracts/codex_cli_decommission_plan_v1.md"

echo "=== NS-CODEX-REGISTRY-GUARD-v1 | RUN_ALL ==="
echo "root=$ROOT"

fail() {
  echo "FAIL: $1"
  exit 1
}

echo "[1/5] check registry exists"
test -f "$REGISTRY" || fail "missing registry: $REGISTRY"

echo "[2/5] check decommission exists"
test -f "$DECOMMISSION" || fail "missing decommission: $DECOMMISSION"

echo "[3/5] check registry required sections"
for section in "Runtime Identity" "Codex Config" "Installed Skills" "Execution Evidence"; do
  rg -q "^## ${section}$" "$REGISTRY" || fail "missing required section in registry: ${section}"
done

echo "[4/5] check evidence path patterns are matchable"
find artifacts/w3_l2b -type f -name "codex.invocation.txt" | rg -q . || fail "no match: artifacts/w3_l2b/**/codex.invocation.txt"
find artifacts/w3_l2b -type f -name "codex.last_message.txt" | rg -q . || fail "no match: artifacts/w3_l2b/**/codex.last_message.txt"
find artifacts/w3_l2b -type f -name "codex.exitcode.txt" | rg -q . || fail "no match: artifacts/w3_l2b/**/codex.exitcode.txt"
find artifacts/w3_l2b -type f -name "confirm.receipt.json" | rg -q . || fail "no match: artifacts/w3_l2b/**/confirm.receipt.json"

echo "[5/5] check no direct ~/bin/codex wrapper usage in scripts"
if rg -n --no-heading \
  --glob '!scripts/guards/ns_codex_registry_guard_v1_run_all.sh' \
  -e '/Users/dylanyeh/bin/codex' \
  -e '~\/bin\/codex([^[:alnum:]_-]|$)' \
  -e '\$HOME/bin/codex([^[:alnum:]_-]|$)' \
  -e '\$\{HOME\}/bin/codex([^[:alnum:]_-]|$)' \
  scripts; then
  fail "forbidden wrapper usage detected in scripts"
fi

echo "PASS"
exit 0
