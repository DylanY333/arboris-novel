#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ENTRY="${ROOT_DIR}/skills/plane-import/entry.sh"

tmp_json="$(mktemp /tmp/plane-import-smoke.XXXXXX)"
cat > "${tmp_json}" <<'JSON'
{"version":"skill_smoke_v1","workspace_slug":"novel-system","tasks":[{"task_id":"SKILL-SMOKE","title":"smoke","project":"Factory","type":"spec","summary":"smoke","depends_on":[]}]}
JSON

stdin_out="$(cat "${tmp_json}" | PLANE_IMPORT_DRYRUN=1 bash "${ENTRY}" - 2>&1 || true)"
if ! echo "${stdin_out}" | grep -q "JSON_OK=true"; then
  echo "RESULT=FAIL reason=stdin_json_not_ok"
  exit 1
fi
if ! echo "${stdin_out}" | grep -q "LOCAL_SHA256="; then
  echo "RESULT=FAIL reason=stdin_missing_sha"
  exit 1
fi
if ! echo "${stdin_out}" | grep -q "DRYRUN=true"; then
  echo "RESULT=FAIL reason=stdin_dryrun_missing"
  exit 1
fi

file_out="$(PLANE_IMPORT_DRYRUN=1 bash "${ENTRY}" "${tmp_json}" 2>&1 || true)"
if ! echo "${file_out}" | grep -q "JSON_OK=true"; then
  echo "RESULT=FAIL reason=file_json_not_ok"
  exit 1
fi
if ! echo "${file_out}" | grep -q "LOCAL_SHA256="; then
  echo "RESULT=FAIL reason=file_missing_sha"
  exit 1
fi
if ! echo "${file_out}" | grep -q "DRYRUN=true"; then
  echo "RESULT=FAIL reason=file_dryrun_missing"
  exit 1
fi

if command -v pbpaste >/dev/null 2>&1; then
  if command -v pbcopy >/dev/null 2>&1; then
    if cat "${tmp_json}" | pbcopy; then
      clip_out="$(PLANE_IMPORT_DRYRUN=1 bash "${ENTRY}" --paste 2>&1 || true)"
      if ! echo "${clip_out}" | grep -q "JSON_OK=true"; then
        echo "RESULT=FAIL reason=clip_json_not_ok"
        exit 1
      fi
      if ! echo "${clip_out}" | grep -q "LOCAL_SHA256="; then
        echo "RESULT=FAIL reason=clip_missing_sha"
        exit 1
      fi
      if ! echo "${clip_out}" | grep -q "DRYRUN=true"; then
        echo "RESULT=FAIL reason=clip_dryrun_missing"
        exit 1
      fi
    else
      echo "SKIP_CLIPBOARD=true"
    fi
  else
    echo "SKIP_CLIPBOARD=true"
  fi
else
  echo "RESULT=FAIL reason=missing_pbpaste"
  exit 1
fi

echo "RESULT=PASS"
