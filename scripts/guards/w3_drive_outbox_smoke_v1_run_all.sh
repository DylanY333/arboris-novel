#!/usr/bin/env bash
# W3 drive outbox smoke guard.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
BUILDER="${ROOT}/scripts/tools/w3_drive_outbox_builder_v1.py"

fail() {
  echo "RESULT=FAIL reason=$1" >&2
  exit 1
}

if [[ -n "$(git -C "${ROOT}" status --porcelain)" ]]; then
  fail "repo_dirty_before"
fi

out="$(python3 "${BUILDER}" --dryrun)"
echo "${out}"

if ! echo "${out}" | rg -q "OUTBOX_BUILDER_RUN=OK"; then
  fail "missing_builder_ok"
fi

out_dir="$(echo "${out}" | rg "^OUTBOX_DIR=" | tail -n1 | cut -d= -f2-)"
if [[ -z "${out_dir}" ]]; then
  fail "missing_outbox_dir"
fi

if [[ ! -f "${out_dir}/writebacks.json" ]]; then
  fail "missing_writebacks_json"
fi

python3 - <<'PY' "${out_dir}/writebacks.json"
import json,sys
data=json.load(open(sys.argv[1]))
if not isinstance(data, list):
    raise SystemExit("not_array")
print("JSON_OK=true")
PY

if ! echo "${out}" | rg -q "WRITEBACKS_PLANNED="; then
  fail "missing_writebacks_planned"
fi

if [[ -n "$(git -C "${ROOT}" status --porcelain)" ]]; then
  fail "repo_dirty_after"
fi

echo "RESULT=PASS"
