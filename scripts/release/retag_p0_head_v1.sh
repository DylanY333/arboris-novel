#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

echo "=== RETAG P0 TAGS TO HEAD (v1) ==="
echo "root=$ROOT"

P0_TAGS=(
  "NS-PE-911-E2E-FullLoop-v1"
  "NS-UX-120-Consume-Snapshot-SSOT-v1"
)

LOG="docs/worklog/freeze_log.md"
CUR_BRANCH="$(git branch --show-current)"

if [[ "$CUR_BRANCH" != "main" ]]; then
  echo "FAIL: must run on main"
  exit 2
fi

if [[ -n "$(git status --porcelain)" ]]; then
  echo "FAIL: repo not clean"
  git status --porcelain
  exit 2
fi

echo "=== DIAG: existing tags ==="
for tag in "${P0_TAGS[@]}"; do
  if ! git rev-parse -q --verify "refs/tags/${tag}^{}" >/dev/null; then
    echo "FAIL: missing tag: $tag"
    exit 1
  fi
  TAG_SHA="$(git rev-parse --short "refs/tags/${tag}^{}")"
  echo "tag=$tag tag_commit=$TAG_SHA"
done

HEAD_SHA="$(git rev-parse --short HEAD)"
TS="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

echo "=== WORKLOG: append retag records ==="
mkdir -p "$(dirname "$LOG")"
for tag in "${P0_TAGS[@]}"; do
  printf "%s\t%s\t%s\t%s\t%s\n" \
    "$TS" "${tag}__RETAG_HEAD" "N/A" "$HEAD_SHA" "$HEAD_SHA" \
    >> "$LOG"
done

git add "$LOG"
git commit -m "ops(worklog): append retag-head records for P0 tags"

echo "=== RETAG: move tags to HEAD ==="
for tag in "${P0_TAGS[@]}"; do
  git tag -d "$tag" >/dev/null 2>&1 || true
  git tag -a "$tag" -m "retag: enforce tag=head SSOT"
done

echo "=== VERIFY: tag_commit == head ==="
NEW_HEAD="$(git rev-parse --short HEAD)"
echo "head=$NEW_HEAD"
for tag in "${P0_TAGS[@]}"; do
  TAG_SHA="$(git rev-parse --short "refs/tags/${tag}^{}")"
  echo "tag=$tag tag_commit=$TAG_SHA"
  if [[ "$TAG_SHA" != "$NEW_HEAD" ]]; then
    echo "FAIL: tag not pointing to HEAD: $tag"
    exit 1
  fi
done

echo "PASS"
exit 0
