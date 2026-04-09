#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ENTRY="${ROOT_DIR}/skills/plane-import/entry.sh"

tmp_json="$(mktemp /tmp/plane-import-smoke.XXXXXX.json)"
cat > "${tmp_json}" <<'JSON'
{"version":"skill_smoke_v1","workspace_slug":"novel-system","tasks":[{"task_id":"SKILL-SMOKE","title":"smoke","project":"Factory","type":"spec","summary":"smoke","depends_on":[]}]}
JSON

output="$(PLANE_IMPORT_DRYRUN=1 bash "${ENTRY}" "${tmp_json}" 2>&1 || true)"

if ! echo "${output}" | grep -q "JSON_OK=true"; then
  echo "RESULT=FAIL reason=json_not_ok"
  exit 1
fi
if ! echo "${output}" | grep -q "LOCAL_SHA256="; then
  echo "RESULT=FAIL reason=missing_sha"
  exit 1
fi
if ! echo "${output}" | grep -q "DRYRUN=true"; then
  echo "RESULT=FAIL reason=dryrun_missing"
  exit 1
fi

echo "RESULT=PASS"
