#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
FETCHER="${ROOT}/scripts/tools/w3_fetch_remote_queue_v1.sh"

fail() {
  echo "RESULT=FAIL reason=$1" >&2
  exit 1
}

if [[ -n "$(git -C "${ROOT}" status --porcelain)" ]]; then
  fail "repo_dirty_before"
fi

out="$("${FETCHER}")"
echo "${out}"

if ! echo "${out}" | grep -E -q "REMOTE_QUEUE_FOUND="; then
  fail "missing_remote_queue_found"
fi

if ! echo "${out}" | grep -E -q "^REMOTE_QUEUE_PATH="; then
  fail "missing_remote_queue_path"
fi
if ! echo "${out}" | grep -E -q "^LOCAL_QUEUE_PATH="; then
  fail "missing_local_queue_path"
fi
if ! echo "${out}" | grep -E -q "^TASKS_IMPORTED="; then
  fail "missing_tasks_imported"
fi

if echo "${out}" | grep -E -q "REMOTE_QUEUE_FOUND=true"; then
  local_path="$(echo "${out}" | grep -E "^LOCAL_QUEUE_PATH=" | tail -n1 | cut -d= -f2-)"
  if [[ -z "${local_path}" || ! -f "${local_path}" ]]; then
    fail "missing_local_queue"
  fi
  if [[ "$(basename "${local_path}")" != w3_spec_ready_queue.*.json ]]; then
    fail "local_queue_name_invalid"
  fi
  python3 - <<'PY' "${local_path}"
import json,sys
data=json.load(open(sys.argv[1]))
if not isinstance(data, list):
    raise SystemExit("not_array")
PY
else
  if ! echo "${out}" | grep -E -q "TASKS_IMPORTED=0"; then
    fail "missing_tasks_imported_zero"
  fi
fi

if [[ -n "$(git -C "${ROOT}" status --porcelain)" ]]; then
  fail "repo_dirty_after"
fi

echo "RESULT=PASS"
