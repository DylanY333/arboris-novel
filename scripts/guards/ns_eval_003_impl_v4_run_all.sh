#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"

TASK_ID="NS-EVAL-003-Impl-v4"

ALLOWED_1="backend/app/services/evaluator/rag_setting_evaluator_v1.py"
ALLOWED_2="backend/tests/evaluator/test_rag_setting_evaluator_v1.py"
ALLOWED_3="scripts/guards/ns_eval_003_impl_v4_run_all.sh"

SSOT_PATH="openspec/specs/eval/rag_setting_evaluator_constants_v1.md"

fail() {
  echo "FAIL: $*" >&2
  exit 1
}

echo "=== ${TASK_ID} :: Preflight ==="
echo "repo_root=${ROOT_DIR}"

echo
echo "=== git status --porcelain ==="
git status --porcelain || true

echo
echo "=== Scope Guard (tracked + untracked) ==="
STATUS_LINES="$(git status --porcelain || true)"
if [[ -z "${STATUS_LINES}" ]]; then
  echo "OK: working tree clean"
else
  while IFS= read -r line; do
    [[ -z "$line" ]] && continue
    rest="${line:3}"
    if [[ "$rest" == *" -> "* ]]; then
      path="${rest##* -> }"
    else
      path="$rest"
    fi
    if [[ "$path" != "$ALLOWED_1" && "$path" != "$ALLOWED_2" && "$path" != "$ALLOWED_3" ]]; then
      fail "workspace not clean: out-of-scope change detected: ${path}"
    fi
  done <<< "${STATUS_LINES}"
  echo "OK: all workspace changes (if any) are within allowed scope"
fi

echo
echo "=== SSOT Existence Check ==="
if [[ ! -f "$SSOT_PATH" ]]; then
  fail "SSOT missing: ${SSOT_PATH}"
fi
echo "OK: SSOT exists: ${SSOT_PATH}"

echo
echo "=== SSOT ↔ Runtime Constants Alignment (keys + values) ==="
python3 - <<'PY'
import re
import sys
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 60

ssot_path = Path("openspec/specs/eval/rag_setting_evaluator_constants_v1.md")
text = ssot_path.read_text(encoding="utf-8")

rx = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*:\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)\s*$")
ssot = {}
for line in text.splitlines():
    m = rx.match(line)
    if not m:
        continue
    k = m.group(1)
    v = Decimal(m.group(2))
    if k in ssot:
        print(f"FAIL: duplicate key in SSOT: {k}")
        sys.exit(1)
    ssot[k] = v

from backend.app.services.evaluator.rag_setting_evaluator_v1 import get_constants  # noqa: E402

rt = get_constants()
if not isinstance(rt, dict):
    print("FAIL: runtime get_constants() did not return dict")
    sys.exit(1)

if set(rt.keys()) != set(ssot.keys()):
    missing = sorted(set(ssot.keys()) - set(rt.keys()))
    extra = sorted(set(rt.keys()) - set(ssot.keys()))
    print("FAIL: runtime constants keys mismatch")
    print(f"missing={missing}")
    print(f"extra={extra}")
    sys.exit(1)

tol = Decimal("1e-12")
bad = []
for k, ssot_v in ssot.items():
    rt_v = rt[k]
    try:
        rt_dec = Decimal(str(rt_v))
    except Exception:
        bad.append((k, str(ssot_v), f"non-numeric:{rt_v!r}"))
        continue
    if (rt_dec - ssot_v).copy_abs() > tol:
        bad.append((k, str(ssot_v), str(rt_dec)))

if bad:
    print("FAIL: runtime constants values mismatch (tolerance=1e-12)")
    for k, ev, av in bad:
        print(f"{k}: expected={ev} actual={av}")
    sys.exit(1)

print("OK: runtime constants exactly align with SSOT (keys + values)")
PY

echo
echo "=== pytest -q backend/tests/evaluator/test_rag_setting_evaluator_v1.py -o addopts= ==="
pytest -q backend/tests/evaluator/test_rag_setting_evaluator_v1.py -o addopts=

echo
echo "PASS: all guards passed"
exit 0
