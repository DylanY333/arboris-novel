#!/usr/bin/env bash
set -euo pipefail

echo "=== NS-OPS-P4-POLICY-PACK-SMOKE-v1 | RUN_ALL ==="
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
echo "root=${root}"
cd "${root}"

out="artifacts/evidence/NS-UX-P4-205-239.policy_pack_smoke_v1.stdout.txt"
tmp="$(mktemp)"
trap "rm -f ${tmp}" EXIT

./scripts/guards/ns_evidence_meta_guard_v1_run_all.sh | tee "${tmp}"
echo "exit=$?" | tee -a "${tmp}"

# Best-effort extract policy lines
{
  rg -n "^POLICY_NSUX2(0[5-9]|1[0-9]|2[0-9]|3[0-9])=" "${tmp}" \
    | sed -E "s/^.*(POLICY_NSUX2(0[5-9]|1[0-9]|2[0-9]|3[0-9])=.*)$/\1/" \
    || true
  rg -n "^exit=" "${tmp}" | tail -n 1 | sed -E "s/^.*(exit=.*)$/\1/" || true
} > "${out}"

req=(
  "POLICY_NSUX205=PASS"
  "POLICY_NSUX216=PASS"
  "POLICY_NSUX229=PASS"
  "POLICY_NSUX233=PASS"
  "POLICY_NSUX234=PASS"
  "POLICY_NSUX239=PASS"
  "exit=0"
)

for r in "${req[@]}"; do
  if ! rg -n --fixed-strings "${r}" "${tmp}" >/dev/null; then
    echo "FAIL: missing required signal: ${r}"
    echo "policy_pack=${out}"
    exit 1
  fi
done

echo "PASS"
echo "policy_pack=${out}"
