#!/usr/bin/env bash
set -euo pipefail

# Phase 1 autonomy policy guard
# Validates the SSOT document and optionally checks a provided domain list
# against the allowed Phase 1 execution domains.

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
POLICY_DOC="${ROOT}/docs/mswea/contracts/autonomy_phase1_policy_ssot_v1.md"
INPUT_PATH="${1:-}"           # optional: path to domain list (newline/comma separated)
ENV_DOMAINS="${PHASE1_DOMAINS:-}" # optional: comma/space separated domains

policy_rel="${POLICY_DOC#${ROOT}/}"

if [[ ! -f "${POLICY_DOC}" ]]; then
  echo "RESULT=FAIL reason=missing_policy_doc"
  exit 1
fi

if ! git -C "${ROOT}" ls-files --error-unmatch "${policy_rel}" >/dev/null 2>&1; then
  echo "INFO=policy_doc_untracked_allowing_local_test"
fi

set +e
output="$(
python3 - "${POLICY_DOC}" "${INPUT_PATH}" "${ENV_DOMAINS}" <<'PY'
import json
import re
import sys
from pathlib import Path

doc_path = Path(sys.argv[1])
input_path = sys.argv[2]
env_domains = sys.argv[3]

text = doc_path.read_text(encoding="utf-8")
matches = re.findall(r"```json\s*(.*?)\s*```", text, re.DOTALL)
if len(matches) != 1:
    print("FAIL_REASON_CODE=json_block_missing")
    sys.exit(1)

payload_raw = matches[0].strip()
try:
    data = json.loads(payload_raw)
except json.JSONDecodeError as exc:
    print("FAIL_REASON_CODE=json_parse_error")
    print(f"FAIL_REASON_DETAIL={exc}")
    sys.exit(1)

expected_allowed = ["Factory", "MSWEA Core", "Infra / Ops"]
expected_blocked = ["Novel system"]

# Basic schema checks
if str(data.get("phase")) != "1":
    print("FAIL_REASON_CODE=phase_mismatch")
    sys.exit(1)

if data.get("policy_id") != "autonomy_phase1_policy_ssot_v1":
    print("FAIL_REASON_CODE=policy_id_mismatch")
    sys.exit(1)

allowed = data.get("allowed_domains")
if allowed != expected_allowed:
    print("FAIL_REASON_CODE=allowed_set_mismatch")
    print(f"FAIL_REASON_DETAIL=expected:{expected_allowed};got:{allowed}")
    sys.exit(1)

blocked = data.get("blocked_domains")
if not isinstance(blocked, list) or not blocked:
    print("FAIL_REASON_CODE=blocked_set_missing")
    sys.exit(1)

blocked_lower = {b.lower() for b in blocked}
if "novel system" not in blocked_lower:
    print("FAIL_REASON_CODE=novel_not_blocked")
    sys.exit(1)

allowed_lower = {a.lower() for a in expected_allowed}
if blocked_lower & allowed_lower:
    print("FAIL_REASON_CODE=blocked_overlaps_allowed")
    sys.exit(1)

enforcement = data.get("enforcement", {})
if enforcement.get("fail_on_unknown") is not True:
    print("FAIL_REASON_CODE=enforcement_unknown_disabled")
    sys.exit(1)
if enforcement.get("fail_on_blocked") is not True:
    print("FAIL_REASON_CODE=enforcement_blocked_disabled")
    sys.exit(1)

result_tokens = enforcement.get("result_tokens", {})
if result_tokens.get("pass") != "RESULT=PASS" or result_tokens.get("fail") != "RESULT=FAIL":
    print("FAIL_REASON_CODE=result_tokens_invalid")
    sys.exit(1)

# Optional domain validation
candidates = []
if input_path:
    ip = Path(input_path)
    if not ip.exists():
        print("FAIL_REASON_CODE=domain_file_missing")
        print(f"FAIL_REASON_DETAIL={input_path}")
        sys.exit(1)
    for line in ip.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        for token in line.split(","):
            tok = token.strip()
            if tok:
                candidates.append(tok)

if env_domains.strip():
    for token in env_domains.split(","):
        tok = token.strip()
        if tok:
            candidates.append(tok)

# Deduplicate preserving order
seen = set()
unique_candidates = []
for dom in candidates:
    key = dom.lower()
    if key not in seen:
        unique_candidates.append(dom)
        seen.add(key)

if unique_candidates:
    blocked_lower_map = {b.lower(): b for b in expected_blocked}
    allowed_lower_map = {a.lower(): a for a in expected_allowed}
    for dom in unique_candidates:
        low = dom.lower()
        if low in blocked_lower_map:
            print("FAIL_REASON_CODE=blocked_domain")
            print(f"FAIL_REASON_DETAIL={dom}")
            sys.exit(1)
        if low not in allowed_lower_map:
            print("FAIL_REASON_CODE=unknown_domain")
            print(f"FAIL_REASON_DETAIL={dom}")
            sys.exit(1)
    print(f"DOMAIN_CHECK=PASS count={len(unique_candidates)}")
else:
    print("DOMAIN_CHECK=SKIP no_domains_supplied")

print(f"POLICY_ID={data.get('policy_id')}")
print(f"PHASE={data.get('phase')}")
print(f"ALLOWED_DOMAINS={','.join(expected_allowed)}")
print(f"BLOCKED_DOMAINS={','.join(expected_blocked)}")
print("NOVEL_SYSTEM_BLOCKED=true")
print("ENFORCEMENT=fail_closed")
PY
)"
status=$?
set -e

if [[ ${status} -eq 0 ]]; then
  printf "%s\n" "${output}"
  echo "RESULT=PASS"
  exit 0
else
  printf "%s\n" "${output}"
  reason=$(printf "%s\n" "${output}" | awk -F= '/^FAIL_REASON_CODE=/{print $2; exit}')
  reason=${reason:-policy_violation}
  echo "RESULT=FAIL reason=${reason}"
  exit 1
fi
