#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

TASK_ID="NS-OPS-MERGE-PREP-MAIN-P0-v1"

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
if [[ "$CUR_BRANCH" != task/* ]]; then
  echo "FAIL: must run on task/* branch"
  exit 1
fi

HEAD_SHA="$(git rev-parse --short HEAD)"
printf "head=%s\n" "$HEAD_SHA"

P0_TAGS=(
  "NS-PE-911-E2E-FullLoop-v1"
  "NS-UX-120-Consume-Snapshot-SSOT-v1"
)

echo
printf "=== TAGS: current P0 allowlist ===\n"
for tag in "${P0_TAGS[@]}"; do
  if ! git rev-parse -q --verify "refs/tags/${tag}^{}" >/dev/null; then
    echo "FAIL: missing tag: $tag"
    exit 1
  fi
  TAG_SHA="$(git rev-parse --short "refs/tags/${tag}^{}")"
  printf "tag=%s tag_commit=%s\n" "$tag" "$TAG_SHA"
  if [[ "$TAG_SHA" != "$HEAD_SHA" ]]; then
    echo "NOTE: tag differs from head"
  fi
done

echo
printf "=== HEAD: git log -1 ===\n"
git log -1 --oneline

echo
printf "=== RUN: ns_p0_autotest_v1_run_all.sh ===\n"
bash scripts/guards/ns_p0_autotest_v1_run_all.sh

echo
printf "MERGE_PREP_OK=1\n"
exit 0
