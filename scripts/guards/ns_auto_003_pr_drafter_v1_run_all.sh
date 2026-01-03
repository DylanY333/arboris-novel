#!/usr/bin/env bash
set -euo pipefail

echo "=== NS-AUTO-003-PR-Drafter-v1 | RUN_ALL ==="

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

echo "root=$ROOT"

echo "=== EVD-0 prepare fixtures ==="
mkdir -p artifacts/task_queue artifacts/pr_drafts

cat > artifacts/task_queue/auto-fixture.json <<'JSON'
{
  "task_id": "auto-fixture-001",
  "task_type": "impl_guard_only",
  "source": "artifacts/inbox/guard_fail_stdout.txt",
  "detected_signal": "FAIL",
  "allowed_paths": ["scripts/guards/**"],
  "forbidden_paths": ["openspec/**", "backend/**", ".git/**"],
  "agent_allowed": true,
  "status": "QUEUED"
}
JSON

echo "=== EVD-1 run pr drafter ==="
python3 -m scripts.auto.pr_drafter_v1

echo "=== EVD-2 verify outputs ==="
COUNT="$(ls -1 artifacts/pr_drafts/*.md 2>/dev/null | wc -l | tr -d ' ')"
echo "pr_draft_count=$COUNT"
if [[ "$COUNT" -lt 1 ]]; then
  echo "FAIL: expected at least 1 pr draft"
  exit 1
fi

LATEST="$(ls -1t artifacts/pr_drafts/*.md | head -n 1)"
echo "latest=$LATEST"

grep -q "^Title$" "$LATEST"
grep -q "^Context$" "$LATEST"
grep -q "^Scope$" "$LATEST"
grep -q "^Evidence$" "$LATEST"
grep -q "^Risk & Rollback$" "$LATEST"
grep -q "^Governance$" "$LATEST"
grep -q "status: PROPOSAL (NOT MERGED)" "$LATEST"
grep -q "Commit: NOT PERFORMED" "$LATEST"
grep -q "Merge: NOT PERFORMED" "$LATEST"

echo "=== PASS ==="
