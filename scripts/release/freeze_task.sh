#!/usr/bin/env bash
set -euo pipefail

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
bash "$GUARD" | tee "artifacts/release/${TASK_ID}_${TS}/pre_guard.stdout.txt"
pre_exit="${PIPESTATUS[0]}"
echo "pre_exit=$pre_exit" | tee "artifacts/release/${TASK_ID}_${TS}/pre_guard.exit.txt"
if [[ "$pre_exit" != "0" ]]; then
  echo "FAIL: guard failed before freeze"
  exit 1
fi

echo
echo "=== SQUASH TO ONE COMMIT ==="
BASE="$(git merge-base "$CUR_BRANCH" main)"
git reset --soft "$BASE"
git commit -m "$MSG"

echo
echo "=== POST-GUARD ==="
bash "$GUARD" | tee "artifacts/release/${TASK_ID}_${TS}/post_guard.stdout.txt"
post_exit="${PIPESTATUS[0]}"
echo "post_exit=$post_exit" | tee "artifacts/release/${TASK_ID}_${TS}/post_guard.exit.txt"
if [[ "$post_exit" != "0" ]]; then
  echo "FAIL: guard failed after squash"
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
echo "=== DONE ==="
echo "task=$TASK_ID"
echo "guard=$GUARD"
echo "main=$(git rev-parse --short main)"
exit 0
