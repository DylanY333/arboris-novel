#!/usr/bin/env bash
# W3 preapprove gate: validate planned actions before Human Confirm.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
CHECKER="${ROOT}/scripts/tools/preapprove/check_planned_actions_v1.py"
SSOT_PATH="${ROOT}/docs/mswea/contracts/preapprove_allowlist_ssot_v1.md"
POLICY_SCRIPT="${ROOT}/scripts/tools/w3_codex_failure_policy_v1.py"

fail() {
  echo "RESULT=FAIL reason=$1" >&2
  exit 1
}

L2B_DIR="${1:-${L2B_DIR:-}}"
if [[ -z "${L2B_DIR}" ]]; then
  fail "missing_l2b_dir"
fi
if [[ ! -d "${L2B_DIR}" ]]; then
  fail "l2b_dir_missing"
fi

PROMPT_PATH="${L2B_DIR}/prompt.txt"
META_PATH="${L2B_DIR}/meta.json"
if [[ ! -s "${PROMPT_PATH}" || ! -s "${META_PATH}" ]]; then
  fail "missing_prompt_or_meta"
fi
if [[ ! -f "${CHECKER}" ]]; then
  fail "checker_missing"
fi
if [[ ! -f "${SSOT_PATH}" ]]; then
  fail "ssot_missing"
fi

PLANNED_ACTIONS="${L2B_DIR}/planned_actions.txt"
PLANNED_COMMANDS="${L2B_DIR}/planned_actions.commands.txt"
CHECK_STDOUT="${L2B_DIR}/preapprove.check.stdout.txt"
CHECK_STDERR="${L2B_DIR}/preapprove.check.stderr.txt"
POLICY_PATH="${L2B_DIR}/preapprove.policy.txt"
RECEIPT_PATH="${L2B_DIR}/preapprove.receipt.json"

python3 - <<'PY' "${PROMPT_PATH}" "${META_PATH}" "${PLANNED_ACTIONS}" "${PLANNED_COMMANDS}"
import json
import re
import sys
from pathlib import Path

prompt_path, meta_path, planned_path, commands_path = map(Path, sys.argv[1:5])
prompt = prompt_path.read_text(encoding="utf-8")
meta = json.loads(meta_path.read_text(encoding="utf-8"))
target_file = str(meta.get("target_file") or "docs/UPGRADE.md")
task_id = str(meta.get("task_id") or "unknown")

allowed_paths = []
forbidden_paths = []
section = None
for raw in prompt.splitlines():
    line = raw.rstrip()
    stripped = line.strip()
    if stripped == "scope_lock:":
        section = "scope"
        continue
    if section == "scope" and stripped == "allowed_paths:":
        section = "allowed"
        continue
    if section in {"scope", "allowed"} and stripped == "forbidden_paths:":
        section = "forbidden"
        continue
    if section in {"allowed", "forbidden"} and stripped.startswith("- "):
        value = stripped[2:].strip()
        if section == "allowed":
            allowed_paths.append(value)
        else:
            forbidden_paths.append(value)
        continue
    if section in {"allowed", "forbidden"} and stripped and not stripped.startswith("- "):
        if not line.startswith(" "):
            section = None

gate_cmds = []
for gate in ("G0", "G1", "G2", "G3"):
    m = re.search(rf"^{gate}:\s*(.+)$", prompt, flags=re.MULTILINE)
    if m:
        gate_cmds.append(m.group(1).strip())

planned_lines = [
    f"task_id: {task_id}",
    f"target_file: {target_file}",
    "scope_lock:",
    "  allowed_paths:",
]
planned_lines.extend([f"  - {p}" for p in allowed_paths])
planned_lines.append("  forbidden_paths:")
planned_lines.extend([f"  - {p}" for p in forbidden_paths])
planned_lines.append("gates:")
planned_lines.extend([f"  - {cmd}" for cmd in gate_cmds])

planned_path.write_text("\n".join(planned_lines) + "\n", encoding="utf-8")
commands_path.write_text("\n".join(gate_cmds) + ("\n" if gate_cmds else ""), encoding="utf-8")
PY

set +e
python3 "${CHECKER}" --ssot "${SSOT_PATH}" --planned "${PLANNED_COMMANDS}" >"${CHECK_STDOUT}" 2>"${CHECK_STDERR}"
CHECK_RC=$?
set -e

if [[ "${CHECK_RC}" -eq 0 ]]; then
  PREAPPROVE_OK="true"
  PREAPPROVE_REASON="ok"
else
  PREAPPROVE_OK="false"
  PREAPPROVE_REASON="$(rg -m1 '^DENY reason=' "${CHECK_STDOUT}" | sed -E 's/^DENY reason=([^ ]+).*/\1/' || true)"
  if [[ -z "${PREAPPROVE_REASON}" ]]; then
    PREAPPROVE_REASON="checker_failed"
  fi
fi

if [[ "${PREAPPROVE_OK}" == "false" ]]; then
  policy_out="$(printf '%s\n' '{"failure_class":"unknown","confidence":"low"}' | python3 "${POLICY_SCRIPT}" || true)"
  printf "%s\n" "${policy_out}" > "${POLICY_PATH}"
  policy_decision="$(echo "${policy_out}" | rg -m1 '^DECISION=' | cut -d= -f2- || true)"
  policy_human_required="$(echo "${policy_out}" | rg -m1 '^HUMAN_REQUIRED=' | cut -d= -f2- || true)"
  policy_retry="$(echo "${policy_out}" | rg -m1 '^RETRY=' | cut -d= -f2- || true)"
  policy_reason="$(echo "${policy_out}" | rg -m1 '^REASON=' | cut -d= -f2- || true)"
else
  policy_decision=""
  policy_human_required=""
  policy_retry=""
  policy_reason=""
fi

python3 - <<'PY' \
  "${RECEIPT_PATH}" "${PROMPT_PATH}" "${META_PATH}" "${PLANNED_ACTIONS}" "${PLANNED_COMMANDS}" \
  "${CHECK_STDOUT}" "${CHECK_STDERR}" "${POLICY_PATH}" "${PREAPPROVE_OK}" "${PREAPPROVE_REASON}" \
  "${policy_decision}" "${policy_human_required}" "${policy_retry}" "${policy_reason}"
import json
import os
import sys
from datetime import datetime, timezone

(
    receipt_path,
    prompt_path,
    meta_path,
    planned_path,
    commands_path,
    check_stdout,
    check_stderr,
    policy_path,
    preapprove_ok,
    preapprove_reason,
    policy_decision,
    policy_human_required,
    policy_retry,
    policy_reason,
) = sys.argv[1:15]

payload = {
    "schema": "w3_preapprove_receipt_v1",
    "ts_utc": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
    "ok": preapprove_ok == "true",
    "reason": preapprove_reason,
    "policy": {
        "decision": policy_decision,
        "human_required": policy_human_required,
        "retry": policy_retry,
        "reason": policy_reason,
    },
    "evidence_paths": {
        "prompt": prompt_path,
        "meta": meta_path,
        "planned_actions": planned_path,
        "planned_commands": commands_path,
        "checker_stdout": check_stdout,
        "checker_stderr": check_stderr,
        "policy_output": policy_path if os.path.exists(policy_path) else "",
    },
}
with open(receipt_path, "w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2, sort_keys=True)
    f.write("\n")
PY

echo "PREAPPROVE_OK=${PREAPPROVE_OK}"
echo "PREAPPROVE_REASON=${PREAPPROVE_REASON}"
echo "PREAPPROVE_RECEIPT_PATH=${RECEIPT_PATH}"
if [[ "${PREAPPROVE_OK}" == "false" ]]; then
  echo "POLICY_DECISION=${policy_decision}"
  echo "POLICY_HUMAN_REQUIRED=${policy_human_required}"
  echo "POLICY_RETRY=${policy_retry}"
  echo "POLICY_REASON=${policy_reason}"
  echo "RESULT=FAIL reason=preapprove_failed"
  exit 1
fi
echo "RESULT=PASS"
