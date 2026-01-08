#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

echo "=== NS-GOV-CODEX-PREFLIGHT-v1 | RUN_ALL ==="
echo "root=$ROOT"

# No-arg wrapper for freeze_task / reviewer scripts.
# We validate that the codex preflight tool is runnable and that its
# hard-checks succeed on a clean repo.

TOOL="scripts/gates/codex_preflight_marshal_v1.sh"
test -f "$TOOL" || { echo "FAIL: missing tool: $TOOL"; exit 1; }
test -x "$TOOL" || { echo "FAIL: tool not executable: $TOOL"; exit 1; }
test -f "scripts/gates/_lib_gate_v1.sh" || { echo "FAIL: missing gate lib: scripts/gates/_lib_gate_v1.sh"; exit 1; }

# Minimal "spec" preflight run (no deps/rg required)
bash "$TOOL" \
  --taskid NS-GOV-CODEX-PREFLIGHT-v1 \
  --type spec \
  --allowed docs/contract/codex_preflight_marshal_v1.md

echo "PASS"
exit 0
