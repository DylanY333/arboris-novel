#!/usr/bin/env bash
set -euo pipefail

echo "=== NS-OPS-P3-P4-POLICY-PACK-SMOKE-v1 | RUN_ALL ==="

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${ROOT}"
echo "root=${ROOT}"

# Run meta guard once (source of truth)
META_OUT="artifacts/evidence/NS-UX-P3-P4-205-215._meta_full.stdout.txt"
mkdir -p artifacts/evidence

bash scripts/guards/ns_evidence_meta_guard_v1_run_all.sh > "${META_OUT}"
meta_exit=$?

# Extract policy lines 205-215 only (including TAGMAP/MODTAG etc. is ignored)
POL_OUT="artifacts/evidence/NS-UX-P3-P4-205-215.policy_pack_smoke_v1.stdout.txt"

python3 - <<"PY"
import re, pathlib, sys

meta_path = pathlib.Path("artifacts/evidence/NS-UX-P3-P4-205-215._meta_full.stdout.txt")
out_path = pathlib.Path("artifacts/evidence/NS-UX-P3-P4-205-215.policy_pack_smoke_v1.stdout.txt")

text = meta_path.read_text(encoding="utf-8", errors="replace").splitlines()

wanted = {f"{i:03d}" for i in range(205, 216)}
pol_re = re.compile(r"^POLICY_NSUX(\d{3})=(PASS|FAIL)\b")

out = []
seen = set()
for ln in text:
    m = pol_re.match(ln.strip())
    if not m:
        continue
    tid = m.group(1)
    if tid in wanted:
        if ln not in seen:
            seen.add(ln)
            out.append(ln)

out_path.write_text("\n".join(out) + ("\n" if out else ""), encoding="utf-8")
print(f"WROTE={out_path}")
print(f"LINES={len(out)}")
PY

echo "--- POLICY LINES (205-215) ---"
cat "${POL_OUT}" || true

# Expect: all are PASS
missing=0
fail=0
for i in $(seq 205 215); do
  key=$(printf "POLICY_NSUX%03d=PASS" "${i}")
  if ! rg -n --fixed-strings "${key}" "${POL_OUT}" >/dev/null 2>&1; then
    echo "MISSING_OR_FAIL=${key}"
    missing=1
  fi
done

if [[ "${meta_exit}" != "0" ]]; then
  echo "FAIL: meta_guard_exit=${meta_exit}"
  exit 1
fi

if [[ "${missing}" == "1" ]]; then
  echo "FAIL: expected all POLICY_NSUX205-215=PASS"
  exit 1
fi

echo "PASS"
exit 0
