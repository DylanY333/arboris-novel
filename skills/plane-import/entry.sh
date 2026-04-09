#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
DELIVER_SCRIPT="${ROOT_DIR}/scripts/tools/plane_delivery/deliver_taskmap_to_macb_v1.sh"

fail() {
  echo "JSON_OK=false"
  echo "RESULT=FAIL reason=$1"
  exit 1
}

input_path=""
temp_path=""
mode="${1:-}"
if [[ "${mode}" == "--paste" ]]; then
  if ! command -v pbpaste >/dev/null 2>&1; then
    fail "missing_pbpaste"
  fi
  temp_path="/tmp/plane_import.$(date -u +%Y%m%dT%H%M%SZ).$RANDOM.json"
  pbpaste > "${temp_path}"
  input_path="${temp_path}"
elif [[ -z "${mode}" || "${mode}" == "-" ]]; then
  temp_path="/tmp/plane_import.$(date -u +%Y%m%dT%H%M%SZ).$RANDOM.json"
  cat > "${temp_path}"
  input_path="${temp_path}"
else
  input_path="${mode}"
fi

if [[ ! -s "${input_path}" ]]; then
  fail "empty_input"
fi

if ! python3 - "${input_path}" <<'PY'
import json
import sys
from pathlib import Path

path = Path(sys.argv[1])
try:
    data = json.loads(path.read_text(encoding="utf-8"))
except Exception:
    raise SystemExit(1)

required = {
    "version": str,
    "workspace_slug": str,
    "tasks": list,
}
for key, expected in required.items():
    if key not in data or not isinstance(data[key], expected):
        raise SystemExit(2)
PY
then
  code=$?
  if [[ $code -eq 1 ]]; then
    fail "json_parse_failed"
  fi
  fail "missing_fields"
fi

size_bytes="$(wc -c < "${input_path}" | tr -d '[:space:]')"
sha256="$(shasum -a 256 "${input_path}" | awk '{print $1}')"

echo "LOCAL_PATH=${input_path}"
echo "LOCAL_SIZE_BYTES=${size_bytes}"
echo "LOCAL_SHA256=${sha256}"
echo "JSON_OK=true"

if [[ "${PLANE_IMPORT_DRYRUN:-}" == "1" ]]; then
  echo "DRYRUN=true"
  echo "RESULT=PASS"
  exit 0
fi

if [[ ! -x "${DELIVER_SCRIPT}" ]]; then
  echo "RESULT=FAIL reason=deliver_script_missing"
  exit 1
fi

bash "${DELIVER_SCRIPT}" "${input_path}"
