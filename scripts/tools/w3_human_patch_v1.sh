#!/usr/bin/env bash
# W3 Human Patch Node: record manual/interactive patch into L2B proposed.patch + receipt.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TASK_ID="${TASK_ID:-${1:-}}"
L2B_DIR="${L2B_DIR:-}"
HUMAN_PATCH_TTL_MINUTES="${HUMAN_PATCH_TTL_MINUTES:-60}"

HUMAN_PATCH_OK="false"
HUMAN_PATCH_REASON="unknown"
HUMAN_PATCH_RECEIPT_PATH=""
PATCH_BYTES="0"
PATCH_SHA256=""

latest_l2b_dir_by_name() {
  local task_id="$1"
  local base="${ROOT}/artifacts/w3_l2b/${task_id}"
  if [[ ! -d "${base}" ]]; then
    echo ""
    return 0
  fi
  local latest
  latest="$(ls -1 "${base}" 2>/dev/null | grep -E '^[0-9]{8}T[0-9]{6}Z$' | sort | tail -n 1 || true)"
  if [[ -z "${latest}" ]]; then
    echo ""
    return 0
  fi
  echo "${base}/${latest}"
}

emit_markers() {
  echo "HUMAN_PATCH_OK=${HUMAN_PATCH_OK}"
  echo "HUMAN_PATCH_REASON=${HUMAN_PATCH_REASON}"
  echo "HUMAN_PATCH_RECEIPT_PATH=${HUMAN_PATCH_RECEIPT_PATH}"
  echo "PATCH_BYTES=${PATCH_BYTES}"
  echo "PATCH_SHA256=${PATCH_SHA256}"
}

write_receipt() {
  local ok="$1"
  local reason="$2"
  local task_id="$3"
  local l2b_dir_real="$4"
  local target_file="$5"
  local patch_bytes="$6"
  local patch_sha256="$7"
  local confirm_receipt_path="$8"
  local receipt_path="$9"
  local ttl_minutes="${10}"

  python3 - <<'PY' "${receipt_path}" "${ok}" "${reason}" "${task_id}" "${l2b_dir_real}" "${target_file}" "${patch_bytes}" "${patch_sha256}" "${confirm_receipt_path}" "${ttl_minutes}"
import json
import sys
from datetime import datetime, timedelta, timezone

(
    receipt_path,
    ok,
    reason,
    task_id,
    l2b_dir_real,
    target_file,
    patch_bytes,
    patch_sha256,
    confirm_receipt_path,
    ttl_minutes,
) = sys.argv[1:11]

now = datetime.now(timezone.utc)
try:
    ttl = int(ttl_minutes)
except Exception:
    ttl = 60

payload = {
    "schema": "w3_human_patch_receipt_v1",
    "ts_utc": now.strftime("%Y%m%dT%H%M%SZ"),
    "expires_at_utc": (now + timedelta(minutes=ttl)).strftime("%Y%m%dT%H%M%SZ"),
    "task_id": task_id,
    "l2b_dir": l2b_dir_real,
    "target_file": target_file,
    "patch_bytes": int(patch_bytes) if str(patch_bytes).isdigit() else 0,
    "patch_sha256": patch_sha256,
    "confirm_receipt_path": confirm_receipt_path,
    "ok": ok == "true",
    "reason": reason,
}
with open(receipt_path, "w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2, sort_keys=True)
    f.write("\n")
PY
}

if [[ -z "${L2B_DIR}" ]]; then
  if [[ -z "${TASK_ID}" ]]; then
    HUMAN_PATCH_REASON="missing_task_id_or_l2b_dir"
    emit_markers
    echo "RESULT=FAIL reason=${HUMAN_PATCH_REASON}"
    exit 1
  fi
  L2B_DIR="$(latest_l2b_dir_by_name "${TASK_ID}")"
fi

if [[ -z "${L2B_DIR}" || ! -d "${L2B_DIR}" ]]; then
  HUMAN_PATCH_REASON="l2b_dir_missing"
  emit_markers
  echo "RESULT=FAIL reason=${HUMAN_PATCH_REASON}"
  exit 1
fi

L2B_DIR_REAL="$(cd "${L2B_DIR}" && pwd -P)"
PROMPT_PATH="${L2B_DIR_REAL}/prompt.txt"
META_PATH="${L2B_DIR_REAL}/meta.json"
REPO_PATH="${L2B_DIR_REAL}/repo"
CONFIRM_RECEIPT_PATH="${L2B_DIR_REAL}/confirm.receipt.json"
PROPOSED_PATCH_PATH="${L2B_DIR_REAL}/proposed.patch"
HUMAN_PATCH_RECEIPT_PATH="${L2B_DIR_REAL}/human_patch.receipt.json"

TARGET_FILE=""
ALLOWED_PATHS_JSON="[]"
TASK_ID_FROM_META=""

if [[ ! -s "${PROMPT_PATH}" ]]; then
  HUMAN_PATCH_REASON="prompt_missing"
elif [[ ! -s "${META_PATH}" ]]; then
  HUMAN_PATCH_REASON="meta_missing"
elif [[ ! -d "${REPO_PATH}" ]]; then
  HUMAN_PATCH_REASON="repo_missing"
else
  parsed="$(python3 - <<'PY' "${META_PATH}" "${PROMPT_PATH}"
import json
import sys

meta_path, prompt_path = sys.argv[1:3]
meta = json.load(open(meta_path, encoding='utf-8'))
target_file = str(meta.get('target_file') or '')
task_id = str(meta.get('task_id') or '')
allowed = []
inside = False
for raw in open(prompt_path, encoding='utf-8').read().splitlines():
    line = raw.rstrip('\n')
    stripped = line.strip()
    if stripped == 'allowed_paths:':
        inside = True
        continue
    if inside and stripped == 'forbidden_paths:':
        break
    if inside and stripped.startswith('- '):
        allowed.append(stripped[2:].strip())
print(task_id)
print(target_file)
print(json.dumps(allowed))
PY
)"
  TASK_ID_FROM_META="$(echo "${parsed}" | sed -n '1p')"
  TARGET_FILE="$(echo "${parsed}" | sed -n '2p')"
  ALLOWED_PATHS_JSON="$(echo "${parsed}" | sed -n '3p')"
fi

if [[ -z "${TASK_ID}" ]]; then
  TASK_ID="${TASK_ID_FROM_META}"
fi

if [[ "${HUMAN_PATCH_REASON}" == "unknown" ]]; then
  if [[ -z "${TASK_ID_FROM_META}" || -z "${TARGET_FILE}" ]]; then
    HUMAN_PATCH_REASON="target_or_task_missing"
  elif [[ ! -s "${CONFIRM_RECEIPT_PATH}" ]]; then
    HUMAN_PATCH_REASON="confirm_receipt_missing"
  else
    confirm_ok="$(python3 - <<'PY' "${CONFIRM_RECEIPT_PATH}" "${TASK_ID_FROM_META}" "${L2B_DIR_REAL}"
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

path, task_id, l2b_dir = sys.argv[1:4]
try:
    data = json.load(open(path, encoding='utf-8'))
except Exception:
    print('receipt_invalid')
    raise SystemExit(0)

if data.get('task_id') != task_id:
    print('receipt_invalid')
    raise SystemExit(0)
if str(Path(data.get('l2b_dir', '')).resolve()) != str(Path(l2b_dir).resolve()):
    print('receipt_invalid')
    raise SystemExit(0)
if data.get('result') != 'PASS':
    print('receipt_invalid')
    raise SystemExit(0)

exp = data.get('expires_at_utc')
if exp:
    try:
        exp_dt = datetime.strptime(exp, '%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc)
    except Exception:
        print('receipt_invalid')
        raise SystemExit(0)
    if datetime.now(timezone.utc) > exp_dt:
        print('expired')
        raise SystemExit(0)
else:
    ts = data.get('ts_utc')
    if not ts:
        print('receipt_invalid')
        raise SystemExit(0)
    try:
        ts_dt = datetime.strptime(ts, '%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc)
    except Exception:
        print('receipt_invalid')
        raise SystemExit(0)
    if datetime.now(timezone.utc) - ts_dt > timedelta(minutes=30):
        print('expired')
        raise SystemExit(0)
print('ok')
PY
)"
    if [[ "${confirm_ok}" != "ok" ]]; then
      HUMAN_PATCH_REASON="${confirm_ok}"
    fi
  fi
fi

if [[ "${HUMAN_PATCH_REASON}" == "unknown" ]]; then
  target_ok="$(python3 - <<'PY' "${REPO_PATH}" "${TARGET_FILE}" "${ALLOWED_PATHS_JSON}"
import json
import sys
from pathlib import Path

repo, target_file, allowed_json = sys.argv[1:4]
repo_p = Path(repo)
target = Path(target_file)
if target.is_absolute():
    print('scope_violation')
    raise SystemExit(0)
full = (repo_p / target).resolve()
if not full.is_file():
    print('target_missing')
    raise SystemExit(0)
allowed = json.loads(allowed_json)
if not allowed:
    allowed = ['docs/']
for raw in allowed:
    val = str(raw).strip()
    if not val:
        continue
    if target_file == val or target_file.startswith(val):
        print('ok')
        raise SystemExit(0)
print('scope_violation')
PY
)"
  if [[ "${target_ok}" != "ok" ]]; then
    HUMAN_PATCH_REASON="${target_ok}"
  fi
fi

if [[ "${HUMAN_PATCH_REASON}" == "unknown" ]]; then
  tmp_patch="$(mktemp)"
  trap 'rm -f "${tmp_patch}"' EXIT
  git -C "${REPO_PATH}" diff -- "${TARGET_FILE}" > "${tmp_patch}"
  PATCH_BYTES="$(wc -c < "${tmp_patch}" | tr -d ' ')"
  if [[ "${PATCH_BYTES}" == "0" ]]; then
    HUMAN_PATCH_REASON="no_diff"
  else
    mv "${tmp_patch}" "${PROPOSED_PATCH_PATH}"
    PATCH_SHA256="$(shasum -a 256 "${PROPOSED_PATCH_PATH}" | awk '{print $1}')"
    HUMAN_PATCH_OK="true"
    HUMAN_PATCH_REASON="ok"
    python3 - <<'PY' "${L2B_DIR_REAL}/exec.meta.json" "${TASK_ID_FROM_META}"
import json
import sys
from datetime import datetime, timezone

path, task_id = sys.argv[1:3]
payload = {
    "task_id": task_id,
    "executor": "human-patch",
    "confirmed_by_human": True,
    "executed_at": datetime.now(timezone.utc).isoformat(),
    "codex_exit": 0,
    "source": "w3_human_patch_v1",
}
with open(path, 'w', encoding='utf-8') as f:
    json.dump(payload, f, indent=2, sort_keys=True)
    f.write('\n')
PY
  fi
fi

if [[ "${HUMAN_PATCH_OK}" != "true" ]]; then
  PATCH_BYTES="0"
  PATCH_SHA256=""
fi

write_receipt "${HUMAN_PATCH_OK}" "${HUMAN_PATCH_REASON}" "${TASK_ID_FROM_META:-${TASK_ID}}" \
  "${L2B_DIR_REAL}" "${TARGET_FILE}" "${PATCH_BYTES}" "${PATCH_SHA256}" \
  "${CONFIRM_RECEIPT_PATH}" "${HUMAN_PATCH_RECEIPT_PATH}" "${HUMAN_PATCH_TTL_MINUTES}"

emit_markers
if [[ "${HUMAN_PATCH_OK}" == "true" ]]; then
  echo "RESULT=PASS"
else
  echo "RESULT=FAIL reason=${HUMAN_PATCH_REASON}"
  exit 1
fi
