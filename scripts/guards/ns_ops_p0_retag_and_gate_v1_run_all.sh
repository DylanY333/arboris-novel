#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

TASK_ID="NS-OPS-P0-TAGS-RETAG-ON-TASKBRANCH-Impl-v1"

printf "=== %s | RUN_ALL ===\n" "$TASK_ID"

echo
printf "=== EVD-0 workspace status (porcelain) ===\n"
git status --porcelain
if [[ -n "$(git status --porcelain)" ]]; then
  echo "FAIL: repo not clean"
  exit 1
fi

echo
CUR_BRANCH="$(git branch --show-current)"
HEAD_SHA="$(git rev-parse --short HEAD)"
printf "branch=%s head=%s\n" "$CUR_BRANCH" "$HEAD_SHA"
if [[ "$CUR_BRANCH" != task/* ]]; then
  echo "FAIL: must run on task/* branch"
  exit 1
fi

P0_TAGS=(
  "NS-PE-911-E2E-FullLoop-v1"
  "NS-UX-120-Consume-Snapshot-SSOT-v1"
)

echo
printf "=== RETAG: P0 tags to HEAD ===\n"
for tag in "${P0_TAGS[@]}"; do
  git tag -d "$tag" >/dev/null 2>&1 || true
  git tag -a "$tag" -m "retag: enforce tag=head SSOT (task branch)"
  TAG_SHA="$(git rev-parse --short "refs/tags/${tag}^{}")"
  printf "tag=%s tag_commit=%s\n" "$tag" "$TAG_SHA"
  if [[ "$TAG_SHA" != "$HEAD_SHA" ]]; then
    echo "FAIL: tag not pointing to HEAD: $tag"
    exit 1
  fi
done

echo
printf "=== RUN: P0 delivery gate ===\n"
GATE_OUT="$(bash scripts/guards/ns_p0_delivery_gate_v1_run_all.sh)"
printf "%s\n" "$GATE_OUT"
printf "%s\n" "$GATE_OUT" | rg -n "RETAG_EXECUTED=1" >/dev/null || {
  echo "FAIL: missing RETAG_EXECUTED=1"
  exit 1
}

echo
printf "PASS\n"
exit 0
