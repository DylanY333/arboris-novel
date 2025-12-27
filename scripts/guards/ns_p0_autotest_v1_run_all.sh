#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

echo "=== NS-P0-AUTOTEST-v1 | RUN_ALL ==="
echo "root=$ROOT"
echo

echo "=== EVD-0 workspace status (porcelain) ==="
git status --porcelain
echo

# Hard requirement for daily-run: clean repo (you can relax later if needed)
if [[ -n "$(git status --porcelain)" ]]; then
  echo "FAIL: repo not clean"
  exit 1
fi
echo "OK: repo clean"
echo

echo "=== STEP 1: P0 delivery gate ==="
bash scripts/guards/ns_p0_delivery_gate_v1_run_all.sh
echo "p0_gate_exit=$?"
echo

echo "=== STEP 2: Evidence meta guard ==="
bash scripts/guards/ns_evidence_meta_guard_v1_run_all.sh
echo "meta_guard_exit=$?"
echo

echo "=== STEP 3: tag=HEAD check (P0 tags) ==="
# Adjust tags here if you renamed them
P0_TAGS=(
  "NS-PE-911-E2E-FullLoop-v1"
  "NS-UX-120-Consume-Snapshot-SSOT-v1"
)

HEAD_SHA="$(git rev-parse --short HEAD)"
echo "head=$HEAD_SHA"

for t in "${P0_TAGS[@]}"; do
  if ! git rev-parse -q --verify "refs/tags/${t}^{}" >/dev/null; then
    echo "FAIL: missing tag: $t"
    exit 1
  fi
  TAG_SHA="$(git rev-parse --short "refs/tags/${t}^{}")"
  echo "tag=$t tag_commit=$TAG_SHA"
  if [[ "$TAG_SHA" != "$HEAD_SHA" ]]; then
    echo "FAIL: tag not pointing to HEAD: $t"
    exit 1
  fi
done

SSOT="docs/contract/p0_autotest_auto_retag_policy_v1.md"
RETAG_POLICY="docs/contract/p0_retag_execution_policy_v1.md"
RETAG="scripts/release/retag_p0_head_v1.sh"
CUR_BRANCH="$(git branch --show-current)"
if [[ ! -f "$SSOT" ]]; then
  echo "FAIL: missing SSOT: $SSOT"
  exit 1
fi
if [[ ! -f "$RETAG_POLICY" ]]; then
  echo "FAIL: missing SSOT: $RETAG_POLICY"
  exit 1
fi
if [[ ! -x "$RETAG" ]]; then
  echo "FAIL: missing or non-executable: $RETAG"
  exit 1
fi

echo
echo "=== AUTO-RETAG: P0 tags (autotest PASS) ==="
echo "branch=$CUR_BRANCH policy=$RETAG_POLICY"
if [[ "$CUR_BRANCH" == "main" ]]; then
  bash "$RETAG" || echo "WARN: auto-retag failed (non-blocking)"
elif [[ "$CUR_BRANCH" == task/* ]]; then
  echo "INFO: task/* branch retag allowed by policy"
  for tag in "${P0_TAGS[@]}"; do
    if ! git rev-parse -q --verify "refs/tags/${tag}^{}" >/dev/null; then
      echo "FAIL: missing tag: $tag"
      exit 1
    fi
  done
  for tag in "${P0_TAGS[@]}"; do
    git tag -d "$tag" >/dev/null 2>&1 || true
    git tag -a "$tag" -m "retag: enforce tag=head SSOT (task branch)"
  done
  NEW_HEAD="$(git rev-parse --short HEAD)"
  echo "retag_head=$NEW_HEAD"
  for tag in "${P0_TAGS[@]}"; do
    TAG_SHA="$(git rev-parse --short "refs/tags/${tag}^{}")"
    echo "tag=$tag tag_commit=$TAG_SHA"
    if [[ "$TAG_SHA" != "$NEW_HEAD" ]]; then
      echo "FAIL: tag not pointing to HEAD: $tag"
      exit 1
    fi
  done
else
  bash "$RETAG" || echo "WARN: auto-retag failed (non-blocking)"
fi

echo
echo "PASS"
exit 0
