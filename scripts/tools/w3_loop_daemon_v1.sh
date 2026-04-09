#!/usr/bin/env bash
# W3 loop daemon: single round of W3-03..W3-07.
set -euo pipefail

MODE="${MODE:-auto}"
CONFIRM_EXECUTION="${CONFIRM_EXECUTION:-no}"
AUTO_CODE_ALLOWED="false"
AUTO_CODE_REASON="invalid_input"
AUTO_CODE_CONFIRM="no"
W3_ENABLE_REMOTE_FETCH="${W3_ENABLE_REMOTE_FETCH:-0}"
W3_ENABLE_DRIVE_SENDER="${W3_ENABLE_DRIVE_SENDER:-0}"
AUTO_CODE_CONFIRM_POLICY="${AUTO_CODE_CONFIRM_POLICY:-off}"
AUTO_CODE_CONFIRM_ALLOWLIST="${AUTO_CODE_CONFIRM_ALLOWLIST:-}"
W3_STOP_AFTER_STAGE="${W3_STOP_AFTER_STAGE:-}"

grep_like() {
  grep -E "$@"
}

latest_l2b_dir_by_name() {
  local task_id="$1"
  local base="artifacts/w3_l2b/${task_id}"
  if [[ ! -d "${base}" ]]; then
    echo ""
    return 0
  fi
  local latest
  latest="$(ls -1 "${base}" 2>/dev/null | sort | tail -n 1 || true)"
  if [[ -z "${latest}" ]]; then
    echo ""
    return 0
  fi
  echo "${base}/${latest}"
}

allowlist_has() {
  local needle="$1"
  local list="${AUTO_CODE_CONFIRM_ALLOWLIST}"
  if [[ -z "${needle}" || -z "${list}" ]]; then
    return 1
  fi
  list="${list//,/ }"
  for item in ${list}; do
    if [[ "${item}" == "${needle}" ]]; then
      return 0
    fi
  done
  return 1
}

confirm_token_valid() {
  local token_path="$1"
  local task_id="$2"
  local l2b_dir="$3"
  if [[ ! -s "${token_path}" ]]; then
    echo "false:token_missing"
    return 0
  fi
  python3 - <<'PY' "${token_path}" "${task_id}" "${l2b_dir}"
import json,sys
from datetime import datetime, timezone, timedelta
from pathlib import Path
path, task_id, l2b_dir = sys.argv[1:]
data = json.load(open(path))
if data.get("task_id") != task_id:
    print("false:task_id_mismatch")
    raise SystemExit(0)
stored_l2b = data.get("l2b_dir") or ""
if str(Path(stored_l2b).resolve()) != str(Path(l2b_dir).resolve()):
    print("false:l2b_dir_mismatch")
    raise SystemExit(0)
if data.get("result") != "PASS":
    print("false:result_not_pass")
    raise SystemExit(0)
exp = data.get("expires_at_utc")
ts = data.get("ts_utc")
if exp:
    check = exp
else:
    if not ts:
        print("false:missing_ts")
        raise SystemExit(0)
    check = ts
try:
    when = datetime.strptime(check, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
except Exception:
    print("false:invalid_ts")
    raise SystemExit(0)
if datetime.now(timezone.utc) - when > timedelta(minutes=30):
    print("false:expired")
    raise SystemExit(0)
print("true:ok")
PY
}

pick_latest_valid_confirm_dir() {
  local task_id="$1"
  local base="artifacts/w3_l2b/${task_id}"
  if [[ ! -d "${base}" ]]; then
    return 1
  fi
  local dirs=()
  local path=""
  for path in "${base}"/*; do
    [[ -d "${path}" ]] || continue
    name="$(basename "${path}")"
    if [[ "${name}" =~ ^[0-9]{8}T[0-9]{6}Z$ ]]; then
      dirs+=("${name}")
    fi
  done
  if [[ ${#dirs[@]} -eq 0 ]]; then
    return 1
  fi
  IFS=$'\n' dirs=($(printf '%s\n' "${dirs[@]}" | sort -r))
  unset IFS
  for name in "${dirs[@]}"; do
    cand="${base}/${name}"
    token="${cand}/confirm.receipt.json"
    if [[ ! -s "${token}" ]]; then
      continue
    fi
    ok="$(python3 - <<'PY' "${token}"
import json,sys
from datetime import datetime, timezone
path=sys.argv[1]
data=json.load(open(path))
if data.get("result")!="PASS":
    print("no")
    raise SystemExit(0)
exp=data.get("expires_at_utc")
if not exp:
    print("no")
    raise SystemExit(0)
try:
    exp_dt=datetime.strptime(exp, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
except Exception:
    print("no")
    raise SystemExit(0)
if exp_dt < datetime.now(timezone.utc):
    print("no")
    raise SystemExit(0)
print("yes")
PY
)"
    if [[ "${ok}" == "yes" ]]; then
      echo "${cand}"
      return 0
    fi
  done
  return 1
}

find_latest_valid_human_patch_dir() {
  local task_id="$1"
  local base="artifacts/w3_l2b/${task_id}"
  if [[ -z "${task_id}" || ! -d "${base}" ]]; then
    return 1
  fi
  local dirs=()
  local path=""
  for path in "${base}"/*; do
    [[ -d "${path}" ]] || continue
    local name
    name="$(basename "${path}")"
    if [[ "${name}" =~ ^[0-9]{8}T[0-9]{6}Z$ ]]; then
      dirs+=("${name}")
    fi
  done
  if [[ ${#dirs[@]} -eq 0 ]]; then
    return 1
  fi
  IFS=$'\n' dirs=($(printf '%s\n' "${dirs[@]}" | sort -r))
  unset IFS
  local name=""
  for name in "${dirs[@]}"; do
    local cand="${base}/${name}"
    local receipt="${cand}/human_patch.receipt.json"
    local confirm="${cand}/confirm.receipt.json"
    local patch="${cand}/proposed.patch"
    [[ -s "${receipt}" ]] || continue
    [[ -s "${confirm}" ]] || continue
    [[ -s "${patch}" ]] || continue
    local check_out=""
    check_out="$(python3 - <<'PY' "${receipt}" "${confirm}" "${patch}" "${task_id}" "${cand}"
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

receipt_path, confirm_path, patch_path, expected_task_id, expected_l2b_dir = sys.argv[1:6]
try:
    receipt = json.load(open(receipt_path, encoding="utf-8"))
    confirm = json.load(open(confirm_path, encoding="utf-8"))
except Exception:
    print("no:receipt_or_confirm_invalid")
    raise SystemExit(0)

if receipt.get("ok") is not True:
    print("no:human_receipt_not_ok")
    raise SystemExit(0)
if str(receipt.get("task_id") or "") != expected_task_id:
    print("no:human_task_id_mismatch")
    raise SystemExit(0)
if str(Path(receipt.get("l2b_dir") or "").resolve()) != str(Path(expected_l2b_dir).resolve()):
    print("no:human_l2b_mismatch")
    raise SystemExit(0)

confirm_ok = (confirm.get("ok") is True) or (confirm.get("result") == "PASS")
if not confirm_ok:
    print("no:confirm_not_ok")
    raise SystemExit(0)
exp = confirm.get("expires_at_utc")
if not exp:
    print("no:confirm_missing_expires")
    raise SystemExit(0)
try:
    exp_dt = datetime.strptime(exp, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
except Exception:
    print("no:confirm_invalid_expires")
    raise SystemExit(0)
if datetime.now(timezone.utc) > exp_dt:
    print("no:confirm_expired")
    raise SystemExit(0)

patch_file = Path(patch_path)
if not patch_file.is_file():
    print("no:patch_missing")
    raise SystemExit(0)
patch_bytes = patch_file.stat().st_size
if patch_bytes <= 0:
    print("no:patch_empty")
    raise SystemExit(0)
patch_sha256 = hashlib.sha256(patch_file.read_bytes()).hexdigest()
if str(receipt.get("patch_sha256") or "") != patch_sha256:
    print("no:patch_sha_mismatch")
    raise SystemExit(0)

receipt_patch_bytes = int(receipt.get("patch_bytes") or 0)
effective_patch_bytes = receipt_patch_bytes if receipt_patch_bytes > 0 else patch_bytes
print(f"yes:{effective_patch_bytes}")
PY
)" || true
    if [[ "${check_out}" == yes:* ]]; then
      echo "${cand}|${receipt}|${check_out#yes:}"
      return 0
    fi
  done
  return 1
}

round_start="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "ROUND_START=${round_start}"
echo "MODE=${MODE}"
echo "REMOTE_FETCH_SKIPPED=true"
echo "DRIVE_SENDER_SKIPPED=true"

PULL_TASKS_FOUND=0
L2B_CREATED=0
CODEX_RUNS=0
CODEX_EXIT="UNKNOWN"
CODEX_PATCH_BYTES="-1"
L3_COMMITS=0
L4_WRITEBACKS_OK=0

PULLER_RESULT="PASS"
GENERATOR_RESULT="PASS"
L3_RESULT="PASS"
L4_RESULT="PASS"

L2B_CREATED=0
L2B_FAILED=0
L2B_DIR_CREATED=""
CODEX_L2B_DIR=""
HUMAN_CONFIRM_REQUIRED="false"
HUMAN_CONFIRM_OK="false"
HUMAN_CONFIRM_REUSE="false"
CONFIRM_TOKEN_PATH=""
CONFIRM_TASK_ID=""
CONFIRM_L2B_DIR=""
HUMAN_CONFIRM_L2B_DIR=""
PREAPPROVE_OK="skipped"
PREAPPROVE_REASON="not_run"
PREAPPROVE_RECEIPT_PATH=""
HUMAN_PATCH_REUSE="false"
HUMAN_PATCH_REUSE_REASON="not_checked"
HUMAN_PATCH_L2B_DIR=""
HUMAN_PATCH_RECEIPT_PATH=""
PATCH_SOURCE="none"
DONE_DISPATCH_OK="false"
DONE_DISPATCH_REASON="not_run"
DONE_DISPATCH_RECEIPT=""
DONE_DISPATCH_PAYLOAD=""
allow_task=""
FAILURE_POLICY_DECISION=""
FAILURE_POLICY_HUMAN_REQUIRED=""
FAILURE_POLICY_RETRY=""
FAILURE_POLICY_REASON=""
FAILURE_RECEIPT_PATH=""
CODEX_ENV_GUARD_OK="skipped"
CODEX_ENV_GUARD_REASON=""
CODEX_ENV_FAILURE_RECEIPT_PATH=""

if [[ "${W3_ENABLE_REMOTE_FETCH}" == "1" ]]; then
  echo "REMOTE_FETCH_SKIPPED=false"
  puller_out="$(python3 scripts/tools/w3_pull_spec_ready_tasks_v1.py 2>&1 || true)"
  if echo "${puller_out}" | grep_like -q "RESULT=PASS"; then
    PULLER_RESULT="PASS"
  else
    PULLER_RESULT="FAIL"
  fi
else
  echo "REMOTE_FETCH_SKIPPED=true"
  PULLER_RESULT="PASS"
fi

queue_out="$(
  python3 - <<'PY'
import json
from datetime import datetime, timezone
from pathlib import Path

queue_dir = Path("artifacts/w3_queue/spec_only")
runtime_root = Path("artifacts/w3_queue/runtime")
latest = None
if queue_dir.is_dir():
    for path in sorted(queue_dir.glob("w3_spec_ready_queue.*.json")):
        if not latest or path.stat().st_mtime > latest.stat().st_mtime:
            latest = path

if not latest:
    print("QUEUE_STATUS=missing")
    print("ITEMS_WRITTEN=0")
    raise SystemExit(0)

try:
    payload = json.loads(latest.read_text(encoding="utf-8"))
except Exception:
    print("QUEUE_STATUS=invalid_queue_format")
    print("ITEMS_WRITTEN=0")
    raise SystemExit(0)

if isinstance(payload, list):
    if not all(isinstance(item, dict) for item in payload):
        print("QUEUE_STATUS=invalid_queue_format")
        print("ITEMS_WRITTEN=0")
        print("QUEUE_COUNT=0")
        raise SystemExit(0)
    items = payload
else:
    print("QUEUE_STATUS=invalid_queue_format")
    print("ITEMS_WRITTEN=0")
    print("QUEUE_COUNT=0")
    raise SystemExit(0)

now = datetime.now(timezone.utc).isoformat()
ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
runtime_root.mkdir(parents=True, exist_ok=True)
count = 0
for item in items:
    task_id = item.get("task_id")
    plane_wid = item.get("plane_wid")
    state_name = item.get("state_name")
    labels = item.get("labels") if isinstance(item.get("labels"), list) else None
    router_route = item.get("router_route") or "Spec-only"
    record = {
        "task_id": task_id,
        "plane_wid": plane_wid,
        "state_name": state_name,
        "router_route": router_route,
        "pulled_at": item.get("pulled_at") or now,
        "labels": labels,
    }
    target_dir = runtime_root / (str(task_id) if task_id else "unknown")
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / f"{ts}.item.json"
    target.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"ITEM_PATH={target}")
    count += 1

print(f"ITEMS_WRITTEN={count}")
print(f"QUEUE_COUNT={len(items)}")
print("QUEUE_STATUS=ok")
PY
)"

queue_status="$(echo "${queue_out}" | grep_like "^QUEUE_STATUS=" | tail -n1 | cut -d= -f2- || echo missing)"
items_written="$(echo "${queue_out}" | grep_like "^ITEMS_WRITTEN=" | tail -n1 | cut -d= -f2- || echo 0)"
queue_count="$(echo "${queue_out}" | grep_like "^QUEUE_COUNT=" | tail -n1 | cut -d= -f2- || echo 0)"
if [[ "${queue_status}" == "invalid_queue_format" ]]; then
  PULLER_RESULT="FAIL"
  echo "PULLER_RESULT=FAIL reason=invalid_queue_format"
else
  PULLER_RESULT="PASS"
fi
PULL_TASKS_FOUND="${queue_count}"
echo "PULLER_RESULT=${PULLER_RESULT} PULL_TASKS_FOUND=${PULL_TASKS_FOUND}"

CONFIRM_EXECUTION="no"
while IFS= read -r item_path; do
  if [[ -z "${item_path}" ]]; then
    continue
  fi
  eligibility="$(python3 - "${item_path}" <<'PY'
import json
import sys
from pathlib import Path

data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
task_id = data.get("task_id")
state = data.get("state_name")
labels = data.get("labels") if isinstance(data.get("labels"), list) else None
missing = []
if not task_id:
    missing.append("task_id")
if not state:
    missing.append("state_name")
if labels is None:
    missing.append("labels")
if missing:
    print("invalid_input")
    raise SystemExit(0)
if state != "Spec Ready":
    print("wrong_state")
    raise SystemExit(0)
if "allow:auto-code" not in labels:
    print("missing_label")
    raise SystemExit(0)
print("eligible")
PY
)"
  if [[ "${eligibility}" != "eligible" ]]; then
    AUTO_CODE_ALLOWED="false"
    AUTO_CODE_CONFIRM="no"
    AUTO_CODE_REASON="${eligibility}"
    echo "AUTO_CODE_ALLOWED=${AUTO_CODE_ALLOWED}"
    echo "AUTO_CODE_REASON=${AUTO_CODE_REASON}"
    echo "AUTO_CODE_CONFIRM=${AUTO_CODE_CONFIRM}"
    continue
  fi

  gate_out="$(bash scripts/guards/w3_auto_code_gate_v1_run_all.sh --input-json "${item_path}" 2>&1 || true)"
  AUTO_CODE_ALLOWED="$(echo "${gate_out}" | grep_like "^AUTO_CODE_ALLOWED=" | tail -n1 | cut -d= -f2- || echo false)"
  AUTO_CODE_CONFIRM="$(echo "${gate_out}" | grep_like "^CONFIRM_EXECUTION=" | tail -n1 | cut -d= -f2- || echo no)"
  AUTO_CODE_REASON="$(echo "${gate_out}" | grep_like "^REASON=" | tail -n1 | cut -d= -f2- || echo invalid_input)"
  if [[ "${AUTO_CODE_ALLOWED}" == "true" ]]; then
    task_id_for_policy="$(python3 - "${item_path}" <<'PY'
import json
import sys
from pathlib import Path
data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
print(str(data.get("task_id") or ""))
PY
)"
    if [[ "${AUTO_CODE_CONFIRM_POLICY}" == "allowlist" ]] && allowlist_has "${task_id_for_policy}"; then
      AUTO_CODE_CONFIRM="yes"
    else
      AUTO_CODE_CONFIRM="no"
    fi
  fi
  echo "AUTO_CODE_ALLOWED=${AUTO_CODE_ALLOWED}"
  echo "AUTO_CODE_REASON=${AUTO_CODE_REASON}"
  echo "AUTO_CODE_CONFIRM=${AUTO_CODE_CONFIRM}"
  if [[ "${AUTO_CODE_ALLOWED}" == "true" ]]; then
    task_id="$(python3 - "${item_path}" <<'PY'
import json
import sys
from pathlib import Path
data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
print(str(data.get("task_id") or "unknown"))
PY
)"
    echo "EFFECTIVE_ROUTE=L2B task_id=${task_id} reason=auto_code_allowed"
    reuse_confirmed="false"
    reuse_dir=""
    if [[ "${AUTO_CODE_CONFIRM_POLICY}" == "allowlist" ]] && allowlist_has "${task_id}"; then
      candidate_dir="$(pick_latest_valid_confirm_dir "${task_id}" || true)"
      if [[ -n "${candidate_dir}" ]]; then
        reuse_confirmed="true"
        reuse_dir="${candidate_dir}"
      fi
    fi
    plane_wid="$(python3 - "${item_path}" <<'PY'
import json
import sys
from pathlib import Path
data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
print(str(data.get("plane_wid") or ""))
PY
)"
    state_name="$(python3 - "${item_path}" <<'PY'
import json
import sys
from pathlib import Path
data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
print(str(data.get("state_name") or ""))
PY
)"
    labels_json="$(python3 - "${item_path}" <<'PY'
import json
import sys
from pathlib import Path
data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
labels = data.get("labels") if isinstance(data.get("labels"), list) else []
print(json.dumps(labels))
PY
)"
    if [[ "${reuse_confirmed}" == "true" ]]; then
      HUMAN_CONFIRM_REUSE="true"
      HUMAN_CONFIRM_L2B_DIR="${reuse_dir}"
      L2B_DIR_CREATED="${reuse_dir}"
      echo "HUMAN_CONFIRM_REUSE=true"
      echo "HUMAN_CONFIRM_L2B_DIR=${HUMAN_CONFIRM_L2B_DIR}"
    else
      l2b_out="$(
        TASK_ID="${task_id}" PLANE_WID="${plane_wid}" STATE_NAME="${state_name}" LABELS="${labels_json}" \
        bash scripts/tools/w3_l2b_prepare_v1.sh 2>&1
      )" || true
      if echo "${l2b_out}" | grep_like -q "^RESULT=PASS"; then
        L2B_CREATED=$((L2B_CREATED + 1))
        if [[ "${AUTO_CODE_CONFIRM_POLICY}" == "allowlist" ]] && allowlist_has "${task_id}"; then
          L2B_DIR_CREATED="$(echo "${l2b_out}" | grep_like "^L2B_DIR=" | tail -n1 | cut -d= -f2-)"
          if [[ -n "${L2B_DIR_CREATED}" ]]; then
            echo "L2B_DIR_CREATED=${L2B_DIR_CREATED}"
            if [[ ! -d "${L2B_DIR_CREATED}/repo" ]]; then
              git -C "." worktree add --detach "${L2B_DIR_CREATED}/repo" HEAD >/dev/null 2>&1 || true
            fi
          fi
        fi
      else
        L2B_FAILED=$((L2B_FAILED + 1))
        GENERATOR_RESULT="FAIL"
      fi
    fi
    if [[ "${AUTO_CODE_CONFIRM_POLICY}" == "allowlist" ]] && allowlist_has "${task_id}"; then
      if [[ -n "${L2B_DIR_CREATED}" ]]; then
        HUMAN_CONFIRM_REQUIRED="true"
        CONFIRM_TASK_ID="${task_id}"
        CONFIRM_L2B_DIR="${L2B_DIR_CREATED}"
        CONFIRM_TOKEN_PATH="${L2B_DIR_CREATED}/confirm.receipt.json"
        prompt_path="${L2B_DIR_CREATED}/prompt.txt"
        prompt_sha="unknown"
        if [[ -s "${prompt_path}" ]]; then
          prompt_sha="$(shasum -a 256 "${prompt_path}" | awk '{print $1}')"
        fi
        req_dir="artifacts/w3_confirm_requests"
        mkdir -p "${req_dir}"
        python3 - <<'PY' "${req_dir}/${task_id}.json" "${task_id}" "${L2B_DIR_CREATED}" "${prompt_path}" "${prompt_sha}"
import json,sys
from datetime import datetime, timezone
path, task_id, l2b_dir, prompt_path, prompt_sha = sys.argv[1:]
payload = {
  "task_id": task_id,
  "l2b_dir": l2b_dir,
  "prompt_path": prompt_path,
  "prompt_sha256": prompt_sha,
  "ts_utc": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
}
with open(path, "w", encoding="utf-8") as f:
  json.dump(payload, f, indent=2, sort_keys=True)
  f.write("\n")
PY
      fi
    fi
  fi
done < <(echo "${queue_out}" | grep_like "^ITEM_PATH=" | cut -d= -f2-)

if [[ "${PULL_TASKS_FOUND}" -eq 0 ]]; then
  echo "AUTO_CODE_ALLOWED=${AUTO_CODE_ALLOWED}"
  echo "AUTO_CODE_REASON=${AUTO_CODE_REASON}"
  echo "AUTO_CODE_CONFIRM=${AUTO_CODE_CONFIRM}"
fi

echo "GENERATOR_RESULT=${GENERATOR_RESULT} L2B_CREATED=${L2B_CREATED}"
echo "HUMAN_CONFIRM_REQUIRED=${HUMAN_CONFIRM_REQUIRED}"
echo "HUMAN_CONFIRM_OK=${HUMAN_CONFIRM_OK}"
echo "HUMAN_CONFIRM_REUSE=${HUMAN_CONFIRM_REUSE}"
echo "HUMAN_CONFIRM_L2B_DIR=${HUMAN_CONFIRM_L2B_DIR}"
echo "CONFIRM_TOKEN_PATH=${CONFIRM_TOKEN_PATH}"
echo "CONFIRM_TASK_ID=${CONFIRM_TASK_ID}"
echo "CONFIRM_L2B_DIR=${CONFIRM_L2B_DIR}"

SKIP_REASON=""
if [[ -n "${AUTO_CODE_CONFIRM_ALLOWLIST}" ]]; then
  allow_task="$(echo "${AUTO_CODE_CONFIRM_ALLOWLIST}" | tr ',' ' ' | awk '{print $1}')"
fi

if [[ "${MODE}" == "drain" ]]; then
  preapprove_l2b_dir="${L2B_DIR_CREATED}"
  if [[ -z "${preapprove_l2b_dir}" && -n "${allow_task}" ]]; then
    preapprove_l2b_dir="$(latest_l2b_dir_by_name "${allow_task}")"
  fi
  if [[ -n "${preapprove_l2b_dir}" ]]; then
    PROMPT_PATH="${preapprove_l2b_dir}/prompt.txt"
    META_PATH="${preapprove_l2b_dir}/meta.json"
    if [[ -s "${PROMPT_PATH}" && -s "${META_PATH}" && -f "scripts/guards/w3_prompt_audit_gate_003_v1_run_all.sh" ]]; then
      audit_out="$(PROMPT_PATH="${PROMPT_PATH}" META_PATH="${META_PATH}" bash scripts/guards/w3_prompt_audit_gate_003_v1_run_all.sh 2>&1 || true)"
      if echo "${audit_out}" | grep_like -q "^PROMPT_AUDIT=PASS"; then
        preapprove_out="$(bash scripts/tools/w3_preapprove_gate_v1.sh "${preapprove_l2b_dir}" 2>&1 || true)"
        PREAPPROVE_OK="$(echo "${preapprove_out}" | grep_like "^PREAPPROVE_OK=" | tail -n1 | cut -d= -f2- || echo false)"
        PREAPPROVE_REASON="$(echo "${preapprove_out}" | grep_like "^PREAPPROVE_REASON=" | tail -n1 | cut -d= -f2- || echo preapprove_failed)"
        PREAPPROVE_RECEIPT_PATH="$(echo "${preapprove_out}" | grep_like "^PREAPPROVE_RECEIPT_PATH=" | tail -n1 | cut -d= -f2- || echo "")"
      else
        PREAPPROVE_OK="false"
        PREAPPROVE_REASON="prompt_audit_fail"
      fi
    else
      PREAPPROVE_OK="false"
      PREAPPROVE_REASON="missing_prompt_or_meta"
    fi
  else
    PREAPPROVE_OK="false"
    PREAPPROVE_REASON="missing_l2b_dir"
  fi
fi

echo "PREAPPROVE_OK=${PREAPPROVE_OK}"
echo "PREAPPROVE_REASON=${PREAPPROVE_REASON}"
echo "PREAPPROVE_RECEIPT_PATH=${PREAPPROVE_RECEIPT_PATH}"

if [[ "${PREAPPROVE_OK}" != "true" && "${MODE}" == "drain" ]]; then
  SKIP_REASON="preapprove_failed"
  HUMAN_CONFIRM_REQUIRED="false"
  HUMAN_CONFIRM_OK="false"
  CONFIRM_EXECUTION="no"
  CONFIRM_TOKEN_PATH=""
fi

if [[ "${MODE}" == "drain" && "${PREAPPROVE_OK}" == "true" ]]; then
  selector_task_id="${allow_task:-${CONFIRM_TASK_ID:-}}"
  selected_human_patch_row=""
  selected_human_patch_dir=""
  selected_human_patch_receipt=""
  selected_human_patch_bytes="0"
  if [[ -n "${selector_task_id}" ]]; then
    selected_human_patch_row="$(find_latest_valid_human_patch_dir "${selector_task_id}" || true)"
    if [[ -n "${selected_human_patch_row}" ]]; then
      IFS='|' read -r selected_human_patch_dir selected_human_patch_receipt selected_human_patch_bytes <<< "${selected_human_patch_row}"
    fi
  fi
  if [[ -n "${selected_human_patch_dir}" ]]; then
    HUMAN_PATCH_REUSE="true"
    HUMAN_PATCH_REUSE_REASON="ok"
    HUMAN_PATCH_L2B_DIR="${selected_human_patch_dir}"
    HUMAN_PATCH_RECEIPT_PATH="${selected_human_patch_receipt}"
    PATCH_SOURCE="human_patch"
    CODEX_L2B_DIR="${selected_human_patch_dir}"
    CODEX_ENV_GUARD_OK="skipped"
    CODEX_ENV_GUARD_REASON="human_patch_reuse"
    CODEX_RUNS=0
    CODEX_EXIT=0
    CODEX_PATCH_BYTES="${selected_human_patch_bytes:-0}"
    HUMAN_CONFIRM_OK="true"
    CONFIRM_EXECUTION="yes"
    if [[ "${SKIP_REASON}" == "codex_env_not_ready" ]]; then
      SKIP_REASON=""
    fi
  fi
fi

if [[ "${MODE}" == "drain" && "${PREAPPROVE_OK}" == "true" && "${HUMAN_PATCH_REUSE}" != "true" ]]; then
  target_for_env="${L2B_DIR_CREATED}"
  if [[ -z "${target_for_env}" && -n "${allow_task}" ]]; then
    target_for_env="$(latest_l2b_dir_by_name "${allow_task}")"
  fi
  # shellcheck disable=SC1091
  source scripts/tools/ns_codex_runtime_env_v1.sh
  guard_out="$(bash scripts/guards/w3_codex_runtime_guard_v1_run_all.sh 2>&1 || true)"
  code_bin_ok="$(echo "${guard_out}" | grep_like "^CODEX_BIN_OK=" | tail -n1 | cut -d= -f2- || echo false)"
  code_home_ok="$(echo "${guard_out}" | grep_like "^CODEX_HOME_OK=" | tail -n1 | cut -d= -f2- || echo false)"
  code_auth_ok="$(echo "${guard_out}" | grep_like "^CODEX_AUTH_OK=" | tail -n1 | cut -d= -f2- || echo false)"
  net_ok="$(echo "${guard_out}" | grep_like "^NETCHECK_OK=" | tail -n1 | cut -d= -f2- || echo false)"
  guard_receipt="$(echo "${guard_out}" | grep_like "^FAIL_RECEIPT_PATH=" | tail -n1 | cut -d= -f2- || true)"
  if echo "${guard_out}" | grep_like -q "^RESULT=PASS"; then
    CODEX_ENV_GUARD_OK="true"
    CODEX_ENV_GUARD_REASON="ok"
  else
    CODEX_ENV_GUARD_OK="false"
    CODEX_ENV_GUARD_REASON="$(echo "${guard_out}" | grep_like "^RESULT=FAIL reason=" | tail -n1 | sed -E 's/^RESULT=FAIL reason=//' || echo codex_env_not_ready)"
    SKIP_REASON="codex_env_not_ready"
    CONFIRM_EXECUTION="no"
    HUMAN_CONFIRM_REQUIRED="false"
    CODEX_RUNS=0
    if [[ -n "${guard_receipt}" && -f "${guard_receipt}" ]]; then
      CODEX_ENV_FAILURE_RECEIPT_PATH="${guard_receipt}"
      FAILURE_RECEIPT_PATH="${guard_receipt}"
      policy_vals="$(python3 - <<'PY' "${guard_receipt}"
import json,sys
d=json.load(open(sys.argv[1]))
p=d.get("policy",{})
print(p.get("decision","ABORT"))
print(p.get("human_required","true"))
print(p.get("retry","false"))
print(p.get("reason","failure_class_unknown_low_confidence"))
PY
)"
      FAILURE_POLICY_DECISION="$(echo "${policy_vals}" | sed -n '1p')"
      FAILURE_POLICY_HUMAN_REQUIRED="$(echo "${policy_vals}" | sed -n '2p')"
      FAILURE_POLICY_RETRY="$(echo "${policy_vals}" | sed -n '3p')"
      FAILURE_POLICY_REASON="$(echo "${policy_vals}" | sed -n '4p')"
    else
      policy_out="$(printf '%s\n' '{"failure_class":"unknown","confidence":"low"}' | python3 scripts/tools/w3_codex_failure_policy_v1.py || true)"
      FAILURE_POLICY_DECISION="$(echo "${policy_out}" | grep_like "^DECISION=" | tail -n1 | cut -d= -f2- || echo ABORT)"
      FAILURE_POLICY_HUMAN_REQUIRED="$(echo "${policy_out}" | grep_like "^HUMAN_REQUIRED=" | tail -n1 | cut -d= -f2- || echo true)"
      FAILURE_POLICY_RETRY="$(echo "${policy_out}" | grep_like "^RETRY=" | tail -n1 | cut -d= -f2- || echo false)"
      FAILURE_POLICY_REASON="$(echo "${policy_out}" | grep_like "^REASON=" | tail -n1 | cut -d= -f2- || echo failure_class_unknown_low_confidence)"
    fi
  fi
  echo "CODEX_ENV_GUARD_OK=${CODEX_ENV_GUARD_OK}"
  echo "CODEX_ENV_GUARD_REASON=${CODEX_ENV_GUARD_REASON}"
  echo "CODEX_ENV_FAILURE_RECEIPT_PATH=${CODEX_ENV_FAILURE_RECEIPT_PATH}"
fi

if [[ "${HUMAN_CONFIRM_REQUIRED}" == "true" && -n "${CONFIRM_TOKEN_PATH}" ]]; then
  token_result="$(confirm_token_valid "${CONFIRM_TOKEN_PATH}" "${CONFIRM_TASK_ID}" "${CONFIRM_L2B_DIR}")"
  token_ok="${token_result%%:*}"
  if [[ "${token_ok}" == "true" ]]; then
    HUMAN_CONFIRM_OK="true"
    CONFIRM_EXECUTION="yes"
  else
    HUMAN_CONFIRM_OK="false"
    CONFIRM_EXECUTION="no"
  fi
  echo "HUMAN_CONFIRM_OK=${HUMAN_CONFIRM_OK}"
  echo "CONFIRM_TOKEN_PATH=${CONFIRM_TOKEN_PATH}"
  echo "CONFIRM_TASK_ID=${CONFIRM_TASK_ID}"
  echo "CONFIRM_L2B_DIR=${CONFIRM_L2B_DIR}"
fi

if [[ "${MODE}" == "drain" && ( "${CONFIRM_EXECUTION}" == "yes" || "${HUMAN_PATCH_REUSE}" == "true" ) ]]; then
  target_dir="${L2B_DIR_CREATED}"
  if [[ "${HUMAN_PATCH_REUSE}" == "true" && -n "${HUMAN_PATCH_L2B_DIR}" ]]; then
    target_dir="${HUMAN_PATCH_L2B_DIR}"
  fi
  if [[ -n "${allow_task}" && -z "${target_dir}" ]]; then
    target_dir="$(latest_l2b_dir_by_name "${allow_task}")"
  fi
  CODEX_L2B_DIR="${target_dir}"
  if [[ -n "${CODEX_L2B_DIR}" ]]; then
    echo "CODEX_L2B_DIR=${CODEX_L2B_DIR}"
  fi
  if [[ "${PREAPPROVE_OK}" != "true" ]]; then
    CONFIRM_EXECUTION="no"
    if [[ -z "${SKIP_REASON}" ]]; then
      SKIP_REASON="preapprove_failed"
    fi
  fi
  if [[ "${CONFIRM_EXECUTION}" == "yes" || "${HUMAN_PATCH_REUSE}" == "true" ]]; then
    if [[ "${HUMAN_PATCH_REUSE}" != "true" ]]; then
      confirm_out="$(CODEX_BIN="${CODEX_BIN:-${HOME}/bin/codex-nvm}" \
        AUTO_CODE_CONFIRM_POLICY="${AUTO_CODE_CONFIRM_POLICY}" \
        AUTO_CODE_CONFIRM_ALLOWLIST="${AUTO_CODE_CONFIRM_ALLOWLIST}" \
        W3_TARGET_TASK_ID="${allow_task:-}" \
        W3_TARGET_L2B_DIR="${CODEX_L2B_DIR}" \
        CONFIRM_EXECUTION="${CONFIRM_EXECUTION}" \
        bash scripts/tools/w3_l2b_confirm_and_run_v1.sh 2>&1 || true)"
      CODEX_RUNS=$((CODEX_RUNS + 1))
      CODEX_EXIT="$(echo "${confirm_out}" | grep_like "^CODEX_EXIT=" | tail -n1 | cut -d= -f2- || echo 0)"
      if [[ -f "${CODEX_L2B_DIR}/proposed.patch" ]]; then
        CODEX_PATCH_BYTES="$(wc -c < "${CODEX_L2B_DIR}/proposed.patch" | tr -d ' ')"
      fi
      echo "CODEX_EXIT=${CODEX_EXIT}"
    else
      echo "CODEX_EXIT=${CODEX_EXIT}"
    fi
  else
    if [[ -z "${SKIP_REASON}" ]]; then
      SKIP_REASON="needs_human_confirm"
    fi
  fi
else
  if [[ -z "${SKIP_REASON}" ]]; then
    SKIP_REASON="needs_human_confirm"
  fi
fi
echo "CONFIRM_EXECUTION=${CONFIRM_EXECUTION} CODEX_RUNS=${CODEX_RUNS} SKIP_REASON=${SKIP_REASON}"
echo "HUMAN_PATCH_REUSE=${HUMAN_PATCH_REUSE}"
echo "HUMAN_PATCH_REUSE_REASON=${HUMAN_PATCH_REUSE_REASON}"
echo "HUMAN_PATCH_L2B_DIR=${HUMAN_PATCH_L2B_DIR}"
echo "HUMAN_PATCH_RECEIPT_PATH=${HUMAN_PATCH_RECEIPT_PATH}"
echo "PATCH_SOURCE=${PATCH_SOURCE}"
if [[ "${HUMAN_PATCH_REUSE}" == "true" && "${CODEX_ENV_GUARD_REASON}" == "human_patch_reuse" ]]; then
  echo "CODEX_ENV_GUARD_OK=skipped"
  echo "CODEX_ENV_GUARD_REASON=human_patch_reuse"
fi
echo "CODEX_PATCH_BYTES=${CODEX_PATCH_BYTES}"

if [[ "${MODE}" == "drain" && "${W3_STOP_AFTER_STAGE}" == "pre_l3" && "${HUMAN_PATCH_REUSE}" == "true" ]]; then
  echo "RESULT=PASS stage_stop=pre_l3"
  exit 0
fi

if [[ "${MODE}" == "drain" && "${CODEX_RUNS}" -gt 0 ]]; then
  codex_failure="false"
  if [[ "${CODEX_EXIT}" != "0" ]]; then
    codex_failure="true"
  fi
  if [[ "${CODEX_EXIT}" == "0" && "${CODEX_PATCH_BYTES}" == "0" ]]; then
    codex_failure="true"
  fi
  if [[ "${codex_failure}" == "true" && -n "${CODEX_L2B_DIR}" ]]; then
    policy_out="$(printf '%s\n' '{"failure_class":"unknown","confidence":"low"}' | python3 scripts/tools/w3_codex_failure_policy_v1.py || true)"
    FAILURE_POLICY_DECISION="$(echo "${policy_out}" | grep_like "^DECISION=" | tail -n1 | cut -d= -f2- || echo ABORT)"
    FAILURE_POLICY_HUMAN_REQUIRED="$(echo "${policy_out}" | grep_like "^HUMAN_REQUIRED=" | tail -n1 | cut -d= -f2- || echo true)"
    FAILURE_POLICY_RETRY="$(echo "${policy_out}" | grep_like "^RETRY=" | tail -n1 | cut -d= -f2- || echo false)"
    FAILURE_POLICY_REASON="$(echo "${policy_out}" | grep_like "^REASON=" | tail -n1 | cut -d= -f2- || echo failure_class_unknown_low_confidence)"
    FAILURE_RECEIPT_PATH="${CODEX_L2B_DIR}/codex_failure.receipt.json"
    python3 - <<'PY' \
      "${FAILURE_RECEIPT_PATH}" "${CONFIRM_TASK_ID}" "${CODEX_L2B_DIR}" "${CODEX_EXIT}" "${CODEX_PATCH_BYTES}" \
      "${FAILURE_POLICY_DECISION}" "${FAILURE_POLICY_HUMAN_REQUIRED}" "${FAILURE_POLICY_RETRY}" "${FAILURE_POLICY_REASON}"
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

(
    out_path,
    task_id,
    l2b_dir,
    codex_exit,
    patch_bytes,
    decision,
    human_required,
    retry,
    reason,
) = sys.argv[1:10]
l2b = Path(l2b_dir)
payload = {
    "schema": "w3_codex_failure_receipt_v1",
    "ts_utc": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
    "task_id": task_id,
    "l2b_dir": l2b_dir,
    "codex_exit": int(codex_exit) if codex_exit.isdigit() else codex_exit,
    "patch_bytes": int(patch_bytes) if patch_bytes.lstrip("-").isdigit() else patch_bytes,
    "policy": {
        "decision": decision,
        "human_required": human_required,
        "retry": retry,
        "reason": reason,
    },
    "evidence_paths": {
        "codex_exitcode": str(l2b / "codex.exitcode.txt"),
        "codex_invocation": str(l2b / "codex.invocation.txt"),
        "codex_last_message": str(l2b / "codex.last_message.txt"),
        "proposed_patch": str(l2b / "proposed.patch"),
    },
}
Path(out_path).write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
PY
    if [[ -z "${SKIP_REASON}" ]]; then
      SKIP_REASON="codex_failure_policy"
    fi
  fi
fi
echo "FAILURE_POLICY_DECISION=${FAILURE_POLICY_DECISION}"
echo "FAILURE_POLICY_HUMAN_REQUIRED=${FAILURE_POLICY_HUMAN_REQUIRED}"
echo "FAILURE_POLICY_RETRY=${FAILURE_POLICY_RETRY}"
echo "FAILURE_POLICY_REASON=${FAILURE_POLICY_REASON}"
echo "FAILURE_RECEIPT_PATH=${FAILURE_RECEIPT_PATH}"

if [[ "${MODE}" == "drain" && ( "${CODEX_RUNS}" -gt 0 || "${HUMAN_PATCH_REUSE}" == "true" ) && "${CODEX_EXIT}" == "0" && "${CODEX_PATCH_BYTES}" != "0" && "${SKIP_REASON}" != "preapprove_failed" && "${SKIP_REASON}" != "codex_failure_policy" ]]; then
  l3_out="$(bash scripts/tools/w3_l3_apply_automator_v1.sh 2>&1 || true)"
  if echo "${l3_out}" | grep_like -q "RESULT=PASS"; then
    L3_RESULT="PASS"
  else
    L3_RESULT="FAIL"
  fi
  L3_COMMITS="$(echo "${l3_out}" | grep_like "^COMMITS_CREATED=" | tail -n1 | cut -d= -f2- || echo 0)"
else
  L3_RESULT="SKIP"
  L3_COMMITS=0
fi
echo "L3_RESULT=${L3_RESULT} L3_COMMITS=${L3_COMMITS}"

if [[ "${MODE}" == "drain" && "${L3_RESULT}" == "PASS" && "${L3_COMMITS}" -gt 0 ]]; then
  l4_out="$(bash scripts/tools/w3_l4_writeback_automator_v1.sh 2>&1 || true)"
  if echo "${l4_out}" | grep_like -q "RESULT=PASS"; then
    L4_RESULT="PASS"
  else
    L4_RESULT="FAIL"
  fi
  L4_WRITEBACKS_OK="$(echo "${l4_out}" | grep_like "^WRITEBACKS_OK=" | tail -n1 | cut -d= -f2- || echo 0)"
else
  L4_RESULT="SKIP"
  L4_WRITEBACKS_OK=0
fi
echo "L4_RESULT=${L4_RESULT} L4_WRITEBACKS_OK=${L4_WRITEBACKS_OK}"

dispatch_task_id="${allow_task:-${CONFIRM_TASK_ID:-}}"
if [[ "${MODE}" == "drain" && "${L3_RESULT}" == "PASS" && "${L3_COMMITS}" -gt 0 && -n "${dispatch_task_id}" && -x "scripts/tools/w3_task_done_dispatch_v1.sh" ]]; then
  dispatch_out="$(TASK_ID="${dispatch_task_id}" bash scripts/tools/w3_task_done_dispatch_v1.sh 2>&1 || true)"
  DONE_DISPATCH_OK="$(echo "${dispatch_out}" | grep_like "^DISPATCH_OK=" | tail -n1 | cut -d= -f2- || echo false)"
  DONE_DISPATCH_REASON="$(echo "${dispatch_out}" | grep_like "^DISPATCH_REASON=" | tail -n1 | cut -d= -f2- || echo dispatch_failed)"
  DONE_DISPATCH_RECEIPT="$(echo "${dispatch_out}" | grep_like "^TASK_DONE_RECEIPT=" | tail -n1 | cut -d= -f2- || echo "")"
  DONE_DISPATCH_PAYLOAD="$(echo "${dispatch_out}" | grep_like "^SEAL_PAYLOAD=" | tail -n1 | cut -d= -f2- || echo "")"
else
  if [[ "${MODE}" != "drain" ]]; then
    DONE_DISPATCH_REASON="skip_mode"
  elif [[ "${L3_RESULT}" != "PASS" || "${L3_COMMITS}" -eq 0 ]]; then
    DONE_DISPATCH_REASON="no_l3_commit"
  elif [[ -z "${dispatch_task_id}" ]]; then
    DONE_DISPATCH_REASON="missing_task_id"
  else
    DONE_DISPATCH_REASON="dispatch_script_missing"
  fi
fi
echo "DONE_DISPATCH_OK=${DONE_DISPATCH_OK}"
echo "DONE_DISPATCH_REASON=${DONE_DISPATCH_REASON}"
echo "DONE_DISPATCH_RECEIPT=${DONE_DISPATCH_RECEIPT}"
echo "DONE_DISPATCH_PAYLOAD=${DONE_DISPATCH_PAYLOAD}"

WRITEBACKS_PLANNED="$(python3 - <<'PY'
import json
from pathlib import Path
root = Path("artifacts/w3_drive/outbox")
latest = None
for path in sorted(root.glob("*")) if root.is_dir() else []:
    if path.is_dir():
        latest = path
if not latest:
    print(0)
    raise SystemExit(0)
wb = latest / "writebacks.json"
if not wb.is_file():
    print(0)
    raise SystemExit(0)
try:
    data = json.loads(wb.read_text(encoding="utf-8"))
    print(len(data) if isinstance(data, list) else 0)
except Exception:
    print(0)
PY
)"

if [[ "${L4_RESULT}" == "PASS" && "${WRITEBACKS_PLANNED:-0}" -gt 0 ]]; then
  if [[ "${W3_ENABLE_DRIVE_SENDER}" == "1" ]]; then
    echo "DRIVE_SENDER_SKIPPED=false"
    if bash scripts/tools/w3_drive_outbox_sender_v1.sh; then
      echo "DRIVE_SENDER_RESULT=PASS"
      echo "DRIVE_DELIVERY_OK=true"
    else
      echo "DRIVE_SENDER_RESULT=FAIL"
      echo "DRIVE_DELIVERY_OK=false"
    fi
  else
    echo "DRIVE_SENDER_SKIPPED=true"
    echo "DRIVE_SENDER_RESULT=SKIP"
  fi
else
  if [[ "${W3_ENABLE_DRIVE_SENDER}" == "1" ]]; then
    echo "DRIVE_SENDER_SKIPPED=false"
  else
    echo "DRIVE_SENDER_SKIPPED=true"
  fi
  echo "DRIVE_SENDER_RESULT=NOOP"
fi

round_end="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "ROUND_END=${round_end}"
echo "RESULT=PASS"
