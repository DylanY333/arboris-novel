#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SSOT_PATH="${ROOT_DIR}/docs/mswea/contracts/w3_auto_code_gate_ssot_v1.md"

fail() {
  echo "RESULT=FAIL"
  exit 1
}

read_ssot() {
  python3 - "${SSOT_PATH}" <<'PY'
import json
import re
import sys
from pathlib import Path

path = Path(sys.argv[1])
text = path.read_text(encoding="utf-8")
match = re.search(r"```json\r?\n(.*?)\r?\n```", text, re.DOTALL)
if not match:
    raise SystemExit("invalid_ssot")
try:
    data = json.loads(match.group(1))
except json.JSONDecodeError:
    raise SystemExit("invalid_ssot")

required_keys = {
    "required_state_name": str,
    "required_labels": list,
    "optional_labels": list,
    "fail_closed": bool,
    "version": str,
}
for key, expected in required_keys.items():
    if key not in data:
        raise SystemExit("invalid_ssot")
    if not isinstance(data[key], expected):
        raise SystemExit("invalid_ssot")
    if expected is list:
        if not all(isinstance(item, str) for item in data[key]):
            raise SystemExit("invalid_ssot")

print(json.dumps(data))
PY
}

validate_input() {
  python3 - "$1" <<'PY'
import json
import sys
from pathlib import Path

path = Path(sys.argv[1])
try:
    data = json.loads(path.read_text(encoding="utf-8"))
except Exception:
    raise SystemExit("invalid_input")

required = {
    "task_id": str,
    "plane_wid": str,
    "state_name": str,
    "labels": list,
}
for key, expected in required.items():
    if key not in data:
        raise SystemExit("invalid_input")
    if not isinstance(data[key], expected):
        raise SystemExit("invalid_input")
if not all(isinstance(item, str) for item in data["labels"]):
    raise SystemExit("invalid_input")

print(json.dumps(data))
PY
}

emit_decision() {
  local allowed="$1"
  local reason="$2"
  if [[ "${allowed}" == "true" ]]; then
    echo "AUTO_CODE_ALLOWED=true"
    echo "CONFIRM_EXECUTION=yes"
  else
    echo "AUTO_CODE_ALLOWED=false"
    echo "CONFIRM_EXECUTION=no"
  fi
  echo "REASON=${reason}"
  echo "RESULT=PASS"
}

input_path=""
if [[ $# -gt 0 ]]; then
  if [[ $# -ne 2 || "$1" != "--input-json" ]]; then
    echo "usage: bash scripts/guards/w3_auto_code_gate_v1_run_all.sh [--input-json <path>]"
    exit 1
  fi
  input_path="$2"
fi

ssot_json=""
if ! ssot_json="$(read_ssot)"; then
  echo "REASON=invalid_ssot"
  echo "RESULT=FAIL"
  exit 1
fi

if [[ -n "${input_path}" ]]; then
  input_json=""
  if ! input_json="$(validate_input "${input_path}")"; then
    echo "REASON=invalid_input"
    echo "RESULT=FAIL"
    exit 1
  fi

  SSOT_JSON="${ssot_json}"
  INPUT_JSON="${input_json}"
  export SSOT_JSON INPUT_JSON
  python3 - <<'PY'
import json
import os

ssot = json.loads(os.environ["SSOT_JSON"])
input_data = json.loads(os.environ["INPUT_JSON"])
required_state = ssot["required_state_name"]
required_labels = set(ssot["required_labels"])
labels = set(input_data["labels"])
state_ok = input_data["state_name"] == required_state
labels_ok = required_labels.issubset(labels)

if state_ok and labels_ok:
    print("AUTO_CODE_ALLOWED=true")
    print("CONFIRM_EXECUTION=yes")
    print("REASON=ok")
    print("RESULT=PASS")
elif not state_ok:
    print("AUTO_CODE_ALLOWED=false")
    print("CONFIRM_EXECUTION=no")
    print("REASON=wrong_state")
    print("RESULT=PASS")
else:
    print("AUTO_CODE_ALLOWED=false")
    print("CONFIRM_EXECUTION=no")
    print("REASON=missing_label")
    print("RESULT=PASS")
PY
  exit 0
fi

smoke_dir="$(mktemp -d)"
trap 'rm -rf "${smoke_dir}"' EXIT

cat > "${smoke_dir}/case1.json" <<'JSON'
{
  "task_id": "T-001",
  "plane_wid": "W-001",
  "state_name": "Spec Ready",
  "labels": ["allow:auto-code", "allow:l3-apply"]
}
JSON

cat > "${smoke_dir}/case2.json" <<'JSON'
{
  "task_id": "T-002",
  "plane_wid": "W-002",
  "state_name": "Spec Ready",
  "labels": []
}
JSON

cat > "${smoke_dir}/case3.json" <<'JSON'
{
  "task_id": "T-003",
  "plane_wid": "W-003",
  "state_name": "In Progress",
  "labels": ["allow:auto-code"]
}
JSON

run_case() {
  local name="$1"
  local path="$2"
  local expected_allowed="$3"
  local expected_confirm="$4"

  local output
  local input_json
  input_json="$(validate_input "${path}")"
  SSOT_JSON="${ssot_json}"
  INPUT_JSON="${input_json}"
  export SSOT_JSON INPUT_JSON
  output="$(
    python3 - <<'PY'
import json
import os

ssot = json.loads(os.environ["SSOT_JSON"])
input_data = json.loads(os.environ["INPUT_JSON"])
required_state = ssot["required_state_name"]
required_labels = set(ssot["required_labels"])
labels = set(input_data["labels"])
state_ok = input_data["state_name"] == required_state
labels_ok = required_labels.issubset(labels)

if state_ok and labels_ok:
    allowed = "true"
    confirm = "yes"
    reason = "ok"
elif not state_ok:
    allowed = "false"
    confirm = "no"
    reason = "wrong_state"
else:
    allowed = "false"
    confirm = "no"
    reason = "missing_label"

print(f"AUTO_CODE_ALLOWED={allowed}")
print(f"CONFIRM_EXECUTION={confirm}")
print(f"REASON={reason}")
print("RESULT=PASS")
PY
  )"

  if ! echo "${output}" | rg -q "AUTO_CODE_ALLOWED=${expected_allowed}"; then
    fail
  fi
  if ! echo "${output}" | rg -q "CONFIRM_EXECUTION=${expected_confirm}"; then
    fail
  fi
  echo "${name}: ${expected_allowed}/${expected_confirm}"
}

run_case "CASE1 allow" "${smoke_dir}/case1.json" "true" "yes"
run_case "CASE2 missing label" "${smoke_dir}/case2.json" "false" "no"
run_case "CASE3 wrong state" "${smoke_dir}/case3.json" "false" "no"

echo "RESULT=PASS"
