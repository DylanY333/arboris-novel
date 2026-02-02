#!/usr/bin/env bash
# W2-PREAPPROVE-001 allowlist checker smoke test.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SSOT="${ROOT}/docs/mswea/contracts/preapprove_allowlist_ssot_v1.md"
CHECKER="${ROOT}/scripts/tools/preapprove/check_planned_actions_v1.py"
PASS_PLAN="/tmp/planned_actions_pass.txt"
FAIL_PLAN="/tmp/planned_actions_fail.txt"

fail() {
  echo "RESULT=FAIL reason=$1"
  exit 1
}

cat <<'EOF' > "${PASS_PLAN}"
cat <<'EOF' > docs/mswea/contracts/example_allowed.txt
chmod +x scripts/guards/example_allowed.sh
bash scripts/guards/w2_05_evidence_adapter_smoke_v1_run_all.sh
python3 scripts/tools/preapprove/check_planned_actions_v1.py --help
git add docs/mswea/contracts/example_allowed.txt
git commit -m "demo"
EOF

cat <<'EOF' > "${FAIL_PLAN}"
rm -rf /tmp/x
EOF

pass_out="$(python3 "${CHECKER}" --ssot "${SSOT}" --planned "${PASS_PLAN}" || true)"
fail_out="$(python3 "${CHECKER}" --ssot "${SSOT}" --planned "${FAIL_PLAN}" || true)"

if echo "${pass_out}" | rg -q "RESULT=PASS"; then
  echo "PASS_DEMO_RESULT=PASS"
else
  echo "PASS_DEMO_RESULT=FAIL"
  echo "${pass_out}"
  fail "pass_demo_failed"
fi

if echo "${fail_out}" | rg -q "RESULT=FAIL"; then
  echo "FAIL_DEMO_RESULT=FAIL"
else
  echo "FAIL_DEMO_RESULT=PASS"
  echo "${fail_out}"
  fail "fail_demo_unexpected_pass"
fi

echo "RESULT=PASS"
