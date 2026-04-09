#!/usr/bin/env bash
# W3 Prompt Audit Gate v1.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
AUDIT_TOOL="${ROOT}/scripts/tools/w3_prompt_audit_gate_v1.py"

fail() {
  local reason="$1"
  echo "RESULT=FAIL reason=${reason}" >&2
  exit 1
}

if [[ ! -f "${AUDIT_TOOL}" ]]; then
  fail "audit_tool_missing"
fi

if [[ -z "${PROMPT_PATH:-}" ]]; then
  fail "prompt_path_missing"
fi

if [[ -z "${META_PATH:-}" ]]; then
  fail "meta_path_missing"
fi

out=""
if ! out="$(python3 "${AUDIT_TOOL}" --prompt "${PROMPT_PATH}" --meta "${META_PATH}" 2>&1)"; then
  echo "${out}"
  fail "audit_failed"
fi

echo "${out}"
