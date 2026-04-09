#!/usr/bin/env bash
# W3 human confirm entrypoint: seal patch + changed files + receipt in L2B dir.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TASK_ID="${TASK_ID:-${1:-}}"

fail() {
  echo "RESULT=FAIL reason=$1" >&2
  exit 1
}

if [[ -z "${TASK_ID}" ]]; then
  fail "missing_task_id"
fi

BASE="${ROOT}/artifacts/w3_l2b/${TASK_ID}"
if [[ ! -d "${BASE}" ]]; then
  fail "l2b_base_missing"
fi

latest=""
for path in "${BASE}"/*; do
  [[ -d "${path}" ]] || continue
  name="$(basename "${path}")"
  if [[ "${name}" =~ ^[0-9]{8}T[0-9]{6}Z$ ]]; then
    if [[ -z "${latest}" || "${name}" > "${latest}" ]]; then
      latest="${name}"
    fi
  fi
done

if [[ -z "${latest}" ]]; then
  fail "l2b_dir_missing"
fi

L2B_DIR="${BASE}/${latest}"
meta="${L2B_DIR}/meta.json"
repo="${L2B_DIR}/repo"

if [[ ! -s "${meta}" ]]; then
  fail "meta_missing"
fi
if [[ ! -d "${repo}" ]]; then
  fail "repo_missing"
fi

target_file="$(python3 - <<'PY' "${meta}"
import json,sys
data=json.load(open(sys.argv[1]))
value=data.get("target_file","")
print(value)
PY
)"

if [[ -z "${target_file}" ]]; then
  fail "target_file_missing"
fi

tmp_patch="$(mktemp)"
tmp_changed="$(mktemp)"
trap 'rm -f "${tmp_patch}" "${tmp_changed}"' EXIT

git -C "${repo}" diff -- "${target_file}" > "${tmp_patch}"
git -C "${repo}" diff --name-only > "${tmp_changed}"

patch_sha256="none"
changed_files_count="0"
if [[ -s "${tmp_patch}" ]]; then
  patch_sha256="$(shasum -a 256 "${tmp_patch}" | awk '{print $1}')"
  changed_files_count="$(wc -l < "${tmp_changed}" | tr -d ' ')"
  target_found="false"
  while IFS= read -r line; do
    [[ -n "${line}" ]] || continue
    if [[ "${line}" == "${target_file}" ]]; then
      target_found="true"
    fi
    if [[ ! "${line}" =~ ^docs/ ]]; then
      fail "scope_violation"
    fi
  done < "${tmp_changed}"
  if [[ "${target_found}" != "true" ]]; then
    fail "target_file_missing_in_changed_files"
  fi
fi

ts_utc="$(date -u +%Y%m%dT%H%M%SZ)"
expires_at_utc="$(date -u -v+30M +%Y%m%dT%H%M%SZ)"

out_patch="${L2B_DIR}/proposed.patch"
out_changed="${L2B_DIR}/changed_files.txt"
out_receipt="${L2B_DIR}/confirm.receipt.json"

if [[ -s "${tmp_patch}" ]]; then
  if [[ -f "${out_patch}" ]]; then
    existing_sha="$(shasum -a 256 "${out_patch}" | awk '{print $1}')"
    if [[ "${existing_sha}" != "${patch_sha256}" ]]; then
      fail "patch_mismatch"
    fi
  else
    mv "${tmp_patch}" "${out_patch}"
  fi
fi

if [[ -s "${tmp_changed}" ]]; then
  if [[ -f "${out_changed}" ]]; then
    if ! cmp -s "${out_changed}" "${tmp_changed}"; then
      fail "changed_files_mismatch"
    fi
  else
    mv "${tmp_changed}" "${out_changed}"
  fi
fi

if [[ -f "${out_receipt}" ]]; then
  python3 - <<'PY' "${out_receipt}" "${TASK_ID}" "${L2B_DIR}" "${target_file}"
import json,sys
path,task_id,l2b_dir,target_file=sys.argv[1:]
data=json.load(open(path))
if data.get("task_id")!=task_id: raise SystemExit(2)
if data.get("l2b_dir")!=l2b_dir: raise SystemExit(3)
if data.get("target_file")!=target_file: raise SystemExit(4)
if data.get("result")!="PASS": raise SystemExit(7)
PY
  if [[ $? -ne 0 ]]; then
    fail "receipt_mismatch"
  fi
else
  python3 - <<'PY' "${out_receipt}" "${TASK_ID}" "${L2B_DIR}" "${target_file}" "${patch_sha256}" "${changed_files_count}" "${ts_utc}" "${expires_at_utc}"
import json,sys
path,task_id,l2b_dir,target_file,patch_sha,count,ts,expires_at=sys.argv[1:]
payload={
  "task_id": task_id,
  "l2b_dir": l2b_dir,
  "target_file": target_file,
  "patch_sha256": patch_sha,
  "changed_files_count": int(count),
  "ts_utc": ts,
  "expires_at_utc": expires_at,
  "result": "PASS",
}
with open(path,"w",encoding="utf-8") as f:
  json.dump(payload,f,indent=2,sort_keys=True)
  f.write("\n")
PY
fi

echo "HUMAN_CONFIRM=yes"
echo "CONFIRM_OK=true"
echo "CONFIRM_TASK_ID=${TASK_ID}"
echo "CONFIRM_L2B_DIR=${L2B_DIR}"
echo "TARGET_FILE=${target_file}"
echo "PATCH_SHA256=${patch_sha256}"
echo "CHANGED_FILES_COUNT=${changed_files_count}"
echo "CONFIRM_EXPIRES_AT_UTC=${expires_at_utc}"
echo "RESULT=PASS human_confirm_done=true"
