#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

echo "=== NS-GOV-FREEZE-TASK-NO-REPLY-PACK-v1 | RUN_ALL ==="

target="scripts/release/freeze_task.sh"
if [[ ! -f "$target" ]]; then
  echo "FAIL: missing $target" >&2
  exit 1
fi

if rg -n "evidence_reply_pack" "$target"; then
  echo "FAIL: freeze_task must not invoke evidence_reply_pack" >&2
  exit 1
fi

echo "PASS"
exit 0
