#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

TASK_ID=""
MODE="dryrun"

for arg in "$@"; do
  case "$arg" in
    TASK_ID=*)
      TASK_ID="${arg#TASK_ID=}"
      ;;
    MODE=*)
      MODE="${arg#MODE=}"
      ;;
  esac
done

fail() {
  echo "RESULT=FAIL reason=$1" >&2
  exit 1
}

if [[ -z "${TASK_ID}" ]]; then
  fail "missing_task_id"
fi

if [[ "${MODE}" != "dryrun" && "${MODE}" != "live" ]]; then
  fail "invalid_mode"
fi

cd "${ROOT}"

if [[ -n "$(git status --porcelain)" ]]; then
  if [[ "${MODE}" == "live" ]]; then
    fail "repo_dirty"
  else
    echo "REPO_DIRTY_OK=1"
  fi
fi

TS="$(date -u '+%Y%m%dT%H%M%SZ')"
JOB_PATH="${ROOT}/data/codex_jobs/${TASK_ID}.job.json"

echo "== W3-0 compile job =="
python3 scripts/tools/wave2_taskcard_to_codex_job_compiler_v1.py >/dev/null
printf 'data/codex_jobs/*.job.json\n' >> .git/info/exclude
[[ -s "${JOB_PATH}" ]] || fail "missing_job_json"

echo "== W3-1 create L2B worktree =="
L2B_BASE="artifacts/w3_l2b_worktree/${TASK_ID}/${TS}"
L2B_WORKTREE="${L2B_BASE}/repo"
EVIDENCE_DIR="${L2B_BASE}/evidence"
PROMPT_FILE="${EVIDENCE_DIR}/job_prompt_l2b.txt"
PATCH_PATH="${L2B_BASE}/proposed.patch"

mkdir -p "${EVIDENCE_DIR}"
git worktree add --detach "${L2B_WORKTREE}" HEAD >/dev/null

cat > "${PROMPT_FILE}" <<PROMPT
You are executing L2B patch-only pilot for task ${TASK_ID}.

Goal: produce a small, safe, non-empty diff suitable for review and later apply window.

Hard rules:
- Only change docs/ (documentation only) to ensure low risk.
- Do NOT touch backend/ frontend/ scripts/ tools/ or any production logic.
- Create exactly one new file:
  docs/l2b_pilot/${TASK_ID}_l2b_note_v1.md
- Content requirements for that file:
  - Title line: "# ${TASK_ID} L2B Pilot Note v1"
  - Include UTC timestamp (you can write a placeholder like {{UTC_TIMESTAMP}}).
  - Include 3 bullets:
    - what you changed
    - why it's safe
    - next step (L3 apply window)
- Do not run tests. Do not commit. Just write the file.

After writing, stop.
PROMPT

echo "L2B_WORKTREE=${L2B_WORKTREE}"
echo "PROMPT_FILE=${PROMPT_FILE}"
echo "NEXT: cd \"${L2B_WORKTREE}\" && \"\$HOME/.local/bin/codex\" exec \"\$(cat \"${PROMPT_FILE}\")\""

echo "== W3-2 export patch (requires codex run) =="
(
  cd "${L2B_WORKTREE}"
  git add -N "docs/l2b_pilot/${TASK_ID}_l2b_note_v1.md" 2>/dev/null || true
  git diff
) > "${PATCH_PATH}"

echo "PATCH_PATH=${PATCH_PATH}"
PATCH_EMPTY=0
if [[ ! -s "${PATCH_PATH}" ]]; then
  PATCH_EMPTY=1
fi

echo "== W3-3 L3 apply check (dryrun only) =="
L3_BRANCH="task/L3-apply-${TASK_ID}-${TS}"
echo "L3_BRANCH=${L3_BRANCH}"

if [[ "${MODE}" == "dryrun" ]]; then
  if [[ "${PATCH_EMPTY}" -eq 0 ]]; then
    git checkout -b "${L3_BRANCH}" >/dev/null
    git apply --check "${PATCH_PATH}"
    git checkout - >/dev/null
    git branch -D "${L3_BRANCH}" >/dev/null
  else
    echo "APPLY_CHECK=SKIP_EMPTY_PATCH"
  fi
else
  [[ "${PATCH_EMPTY}" -eq 0 ]] || fail "empty_patch_live"
  git checkout -b "${L3_BRANCH}" >/dev/null
  git apply --check "${PATCH_PATH}"
  git apply "${PATCH_PATH}"
  git checkout - >/dev/null
fi

echo "== W3-4 payload =="
PAYLOAD_DIR="artifacts/w3_payloads/${TASK_ID}/${TS}"
PAYLOAD_PATH="${PAYLOAD_DIR}/payload.json"
mkdir -p "${PAYLOAD_DIR}"

patch_sha="$(shasum -a 256 "${PATCH_PATH}" | awk '{print $1}')"
cat > "${PAYLOAD_PATH}" <<JSON
{
  "task_id": "${TASK_ID}",
  "mode": "${MODE}",
  "l2b_worktree": "${L2B_WORKTREE}",
  "prompt_file": "${PROMPT_FILE}",
  "patch_path": "${PATCH_PATH}",
  "patch_sha256": "${patch_sha}",
  "l3_branch": "${L3_BRANCH}",
  "evidence_dir": "${EVIDENCE_DIR}"
}
JSON

echo "PAYLOAD_PATH=${PAYLOAD_PATH}"

echo "== W3-5 cleanup worktree =="
git worktree remove --force "${L2B_WORKTREE}" >/dev/null
git worktree prune >/dev/null

if [[ -n "$(git status --porcelain)" ]]; then
  if [[ "${MODE}" == "live" ]]; then
    fail "repo_dirty_after"
  else
    echo "REPO_DIRTY_AFTER_OK=1"
  fi
fi

echo "RESULT=PASS"
