#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"

TASK_ID="NS-EVAL-003-Delta-Constants-v1-RedoA"

ALLOWED_1="openspec/specs/eval/rag_setting_evaluator_constants_v1.md"
ALLOWED_2="scripts/guards/ns_eval_003_delta_constants_v1_run_all.sh"

SSOT_PATH="$ALLOWED_1"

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
    if [[ "$path" != "$ALLOWED_1" && "$path" != "$ALLOWED_2" ]]; then
      fail "workspace not clean: out-of-scope change detected: ${path}"
    fi
  done <<< "${STATUS_LINES}"
  echo "OK: all workspace changes (if any) are within allowed scope"
fi

echo
echo "=== SSOT Exact Match Guard (keys + values) ==="
if [[ ! -f "$SSOT_PATH" ]]; then
  fail "SSOT missing: ${SSOT_PATH}"
fi

python3 - <<'PY'
import re
from decimal import Decimal, getcontext
from pathlib import Path
import sys

getcontext().prec = 60

ssot_path = Path("openspec/specs/eval/rag_setting_evaluator_constants_v1.md")
text = ssot_path.read_text(encoding="utf-8")

rx = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*:\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)\s*$")
parsed = {}

for line in text.splitlines():
    match = rx.match(line)
    if not match:
        continue
    key, raw_value = match.groups()
    value = Decimal(raw_value)
    if key in parsed:
        print(f"FAIL: duplicate key in SSOT: {key}")
        sys.exit(1)
    parsed[key] = value

expected = {
    "precision_k": Decimal("8"),
    "overlap_target": Decimal("0.15"),
    "overlap_denominator": Decimal("0.35"),
    "freshness_days": Decimal("30"),
    "stability_divisor": Decimal("1000"),
}

if set(parsed.keys()) != set(expected.keys()):
    missing = sorted(set(expected.keys()) - set(parsed.keys()))
    extra = sorted(set(parsed.keys()) - set(expected.keys()))
    print("FAIL: SSOT keys mismatch")
    print(f"missing={missing}")
    print(f"extra={extra}")
    sys.exit(1)

tol = Decimal("1e-12")
bad = []
for key, expected_value in expected.items():
    actual_value = parsed[key]
    if (actual_value - expected_value).copy_abs() > tol:
        bad.append((key, str(expected_value), str(actual_value)))

if bad:
    print("FAIL: SSOT values mismatch (tolerance=1e-12)")
    for key, expected_value, actual_value in bad:
        print(f"{key}: expected={expected_value} actual={actual_value}")
    sys.exit(1)

print("OK: SSOT keys and values match expected v1 contract")
PY

echo
echo "PASS: all guards passed"
exit 0
