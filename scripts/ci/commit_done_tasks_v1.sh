#!/usr/bin/env bash
set -euo pipefail

echo "=== CI Commit Completed Tasks v1 ==="

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

if [[ -f .git/index.lock ]]; then
  echo "FAIL: .git/index.lock present"
  exit 1
fi

DONE_DIR="artifacts/task_done"
if [[ ! -d "$DONE_DIR" ]]; then
  echo "No artifacts/task_done; nothing to do."
  exit 0
fi

verify_only_allowed_changes() {
  local -a allowed=("$@")
  local changed
  changed="$(git status --porcelain | awk '{print $2}')"

  if [[ -z "${changed}" ]]; then
    return 0
  fi

  while IFS= read -r f; do
    local ok="no"
    for a in "${allowed[@]}"; do
      if [[ "$f" == "$a" ]]; then ok="yes"; break; fi
    done
    if [[ "$ok" != "yes" ]]; then
      echo "FAIL: unexpected file changed: $f"
      return 1
    fi
  done <<< "${changed}"
}

allowed_files_for_task() {
  local task_id="$1"
  case "$task_id" in
    NS-AUTO-002*)
      printf "%s\n" \
        "scripts/auto/queue_runner_v1.py" \
        "scripts/auto/README.md" \
        "scripts/guards/ns_auto_002_queue_runner_v1_run_all.sh"
      ;;
    NS-AUTO-003*)
      printf "%s\n" \
        "scripts/auto/pr_drafter_v1.py" \
        "scripts/auto/README.md" \
        "scripts/guards/ns_auto_003_pr_drafter_v1_run_all.sh"
      ;;
    *)
      return 2
      ;;
  esac
}

shopt -s nullglob
done_files=("$DONE_DIR"/*.done)
if [[ ${#done_files[@]} -eq 0 ]]; then
  echo "No *.done markers; nothing to do."
  exit 0
fi

for done_path in "${done_files[@]}"; do
  task_id="$(basename "$done_path" .done)"
  echo "--- Processing task: $task_id ---"

  existing_finalize="$(git log --format='%H' -n 1 --grep="^auto(ci): finalize ${task_id}$" || true)"
  if [[ -n "${existing_finalize}" ]]; then
    echo "SKIP_FINALIZE: ${task_id} already finalized at ${existing_finalize}"
    continue
  fi

  allowed=()
  while IFS= read -r line; do
    [[ -n "$line" ]] && allowed+=("$line")
  done < <(allowed_files_for_task "$task_id" || true)
  if [[ ${#allowed[@]} -eq 0 ]]; then
    echo "SKIP: unknown task_id=$task_id (no allowed-files mapping)"
    continue
  fi

  verify_only_allowed_changes "${allowed[@]}"

  to_add=()
  for f in "${allowed[@]}"; do
    [[ -e "$f" ]] && to_add+=("$f")
  done
  to_add+=("$done_path")

  git add "${to_add[@]}"

  if git diff --cached --quiet; then
    echo "NOTE: no staged changes for $task_id; creating empty finalize commit"
    git commit --allow-empty -m "auto(ci): finalize ${task_id}"
  else
    git commit -m "auto(ci): finalize ${task_id}"
  fi

  echo "Committed ${task_id}"
done

echo "=== DONE ==="
