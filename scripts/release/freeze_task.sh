#!/usr/bin/env bash
set -euo pipefail

maybe_retag_p0_head() {
  local retag_script="scripts/release/retag_p0_head_v1.sh"
  if [[ -x "${retag_script}" ]]; then
    echo "=== P0 retag (post-freeze) ==="
    bash "${retag_script}" || {
      echo "FAIL: P0 retag failed: ${retag_script}" >&2
      return 1
    }
    echo "OK: P0 retag complete"
    return 0
  fi
  echo "FAIL: missing or non-executable retag script: ${retag_script}" >&2
  return 1
}

if [[ $# -lt 3 ]]; then
  echo "usage: $0 <TASK_ID> <GUARD_SCRIPT_PATH> <SQUASH_COMMIT_MESSAGE>"
  echo "example: $0 NS-EVAL-003-Impl-v4 scripts/guards/ns_eval_003_impl_v4_run_all.sh \"eval: ...\""
  exit 2
fi

TASK_ID="$1"
GUARD="$2"
MSG="$3"

ROOT="$(git rev-parse --show-toplevel)"
CUR_BRANCH="$(git branch --show-current)"
TS="$(date +%Y%m%d_%H%M%S)"

echo "=== FREEZE_TASK ==="
echo "root=$ROOT"
echo "task=$TASK_ID"
echo "guard=$GUARD"
echo "branch=$CUR_BRANCH"
echo "time=$TS"
cd "$ROOT"

if [[ "$CUR_BRANCH" == "main" ]]; then
  echo "FAIL: do not run freeze_task on main"
  exit 2
fi

if [[ ! -x "$GUARD" ]]; then
  echo "FAIL: guard not executable: $GUARD"
  echo "hint: chmod +x \"$GUARD\""
  exit 2
fi

if [[ -n "$(git status --porcelain)" ]]; then
  echo "FAIL: working tree not clean"
  git status --porcelain
  exit 2
fi

mkdir -p "artifacts/release/${TASK_ID}_${TS}"

echo
echo "=== PRE-GUARD ==="
set +e
bash "$GUARD" > >(tee "artifacts/release/${TASK_ID}_${TS}/pre_guard.stdout.txt")
GUARD_EXIT=$?
set -e
echo "guard_exit=$GUARD_EXIT"
echo "pre_exit=$GUARD_EXIT" | tee "artifacts/release/${TASK_ID}_${TS}/pre_guard.exit.txt"
if [[ "$GUARD_EXIT" -ne 0 ]]; then
  echo "FAIL: guard failed (PRE-GUARD)"
  exit 1
fi

echo
echo "=== SQUASH TO ONE COMMIT ==="
BASE="$(git merge-base "$CUR_BRANCH" main)"
git reset --soft "$BASE"
git commit -m "$MSG"

echo
echo "=== POST-GUARD ==="
set +e
bash "$GUARD" > >(tee "artifacts/release/${TASK_ID}_${TS}/post_guard.stdout.txt")
post_exit=$?
set -e
echo "post_exit=$post_exit" | tee "artifacts/release/${TASK_ID}_${TS}/post_guard.exit.txt"
if [[ "$post_exit" -ne 0 ]]; then
  echo "FAIL: guard failed (POST-GUARD)"
  exit 1
fi

echo
echo "=== FAST-FORWARD MERGE INTO main ==="
git checkout main
git merge --ff-only "$CUR_BRANCH"

echo
echo "=== TAG ==="
git tag -a "$TASK_ID" -m "frozen via scripts/release/freeze_task.sh; guard=$GUARD"

echo
echo "=== DELETE BRANCH ==="
git branch -D "$CUR_BRANCH"

echo

echo
echo "=== WORKLOG: append freeze record ==="
LOG="docs/worklog/freeze_log.md"
mkdir -p "$(dirname "$LOG")"

# HARD-CHECKS (before worklog append)
if [[ "${GUARD_EXIT:-1}" -ne 0 ]]; then
  echo "FAIL: guard_exit=${GUARD_EXIT:-unknown}"
  exit "${GUARD_EXIT:-1}"
fi
echo "OK: guard exit=0"

if ! git rev-parse -q --verify "refs/tags/${TASK_ID}" >/dev/null; then
  echo "FAIL: tag missing: ${TASK_ID}"
  exit 1
fi
echo "OK: tag exists: ${TASK_ID}"

# ensure main is checked out & clean before logging
git checkout -q main
if [[ -n "$(git status --porcelain)" ]]; then
  echo "FAIL: main not clean"
  git status --porcelain
  exit 1
fi
echo "OK: main clean"

MAIN_SHA="$(git rev-parse --short main)"
TAG_SHA="$(git rev-list -n 1 "${TASK_ID}" | cut -c1-7)"
TS="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

printf "%s	%s	%s	%s	%s
" "$TS" "$TASK_ID" "$GUARD" "$MAIN_SHA" "$TAG_SHA" >> "$LOG"
echo "OK: appended to $LOG"

# === WORKLOG COMMIT (required before P0 retag; retag requires clean repo) ===
if ! git diff --quiet -- "$LOG"; then
  echo "=== COMMIT: freeze_log.md (make repo clean for retag) ==="
  git add "$LOG"
  git commit -m "ops(worklog): freeze log append (${TASK_ID})" >/dev/null
fi

# After merge to main + worklog append commit is complete, enforce P0 tag drift elimination.
maybe_retag_p0_head || exit 1

echo "=== DONE ==="
echo "task=$TASK_ID"
echo "guard=$GUARD"
echo "main=$(git rev-parse --short main)"
exit 0
echo
echo "=== POSTCHECK: P0 tags must point to HEAD ==="

# HEAD after freeze (worklog commits may have advanced HEAD)
HEAD_SHA="$(git rev-parse --short HEAD)"
echo "head=${HEAD_SHA}"

# Task tag: existence-only (NOT required to equal HEAD)
if git rev-parse -q --verify "refs/tags/${TASK_ID}^{}" >/dev/null; then
  TASK_TAG_SHA="$(git rev-parse --short "refs/tags/${TASK_ID}^{}")"
  echo "task_tag=${TASK_ID} task_tag_commit=${TASK_TAG_SHA}"
else
  echo "FAIL: missing task tag: ${TASK_ID}" >&2
  exit 1
fi

# Enforce P0 tag drift elimination (P0 tags MUST equal HEAD)
bash scripts/release/retag_p0_head_v1.sh

# Print P0 tag commits for audit (retag script already enforces == HEAD)
for t in "NS-PE-911-E2E-FullLoop-v1" "NS-UX-120-Consume-Snapshot-SSOT-v1"; do
  if git rev-parse -q --verify "refs/tags/${t}^{}" >/dev/null; then
    echo "p0_tag=${t} p0_tag_commit=$(git rev-parse --short "refs/tags/${t}^{}")"
  else
    echo "FAIL: missing P0 tag: ${t}" >&2
    exit 1
  fi
done
