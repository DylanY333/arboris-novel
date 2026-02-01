#!/usr/bin/env bash
# Wave2-06 Failure taxonomy SSOT smoke test.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SSOT="${ROOT}/docs/mswea/contracts/wave2_failure_taxonomy_ssot_v1.md"

fail() {
  echo "RESULT=FAIL reason=$1"
  exit 1
}

if [[ ! -f "${SSOT}" ]]; then
  fail "missing_ssot"
fi

validation_result="$(python3 - <<'PY' "${SSOT}"
import re
import sys
from pathlib import Path

ssot_path = Path(sys.argv[1])
text = ssot_path.read_text(encoding="utf-8")

required_codes = {
    "compile_error",
    "lint_violation",
    "unit_test_failure",
    "integration_test_failure",
    "preapprove_denied",
    "scope_violation",
    "unexpected_diff",
    "empty_output",
    "codex_cli_error",
    "unknown_failure",
}

missing = [code for code in required_codes if re.search(rf"^[-*]\s+{re.escape(code)}\s*$", text, re.M) is None]
if missing:
    print("missing_failure_codes:" + ",".join(sorted(missing)))
    raise SystemExit(1)

required_sections = [
    "## Failure Codes",
    "## STOP Routing",
    "## Evidence Contract",
]
for section in required_sections:
    if section not in text:
        print("missing_section:" + section)
        raise SystemExit(1)

if "Plane Blocked" not in text or "Blocked.reason = failure_code" not in text:
    print("missing_stop_routing")
    raise SystemExit(1)

for token in ("gate", "stdout", "stderr", "exit_code", "job.json"):
    if token not in text:
        print("missing_evidence_field:" + token)
        raise SystemExit(1)

print("ok")
PY
)" || true

if [[ "${validation_result}" != "ok" ]]; then
  fail "structure_invalid:${validation_result}"
fi

echo "RESULT=PASS"
