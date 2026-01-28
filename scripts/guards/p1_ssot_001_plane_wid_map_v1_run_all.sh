#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

ROOT="$(git rev-parse --show-toplevel)"
DOC="${ROOT}/docs/mswea/contracts/plane_wid_map_phase1_v1.md"

if [[ ! -f "${DOC}" ]]; then
  echo "RESULT=FAIL reason=missing_doc"
  exit 1
fi

if output="$(
  python3 - <<'PY'
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

doc = Path("docs/mswea/contracts/plane_wid_map_phase1_v1.md")
text = doc.read_text(encoding="utf-8")
matches = re.findall(r"```json\\s*(.*?)\\s*```", text, re.DOTALL)
if len(matches) != 1:
    print("FAIL: expected single json fence", file=sys.stderr)
    sys.exit(1)

content = matches[0].strip()
try:
    data = json.loads(content)
except json.JSONDecodeError as exc:
    print(f"FAIL: json parse error {exc}", file=sys.stderr)
    sys.exit(1)

wid_map = data.get("wid_map")
if not isinstance(wid_map, list):
    print("FAIL: wid_map must be a list", file=sys.stderr)
    sys.exit(1)

expected = [f"P1-{i:02d}" for i in range(1, 11)]
task_ids = []
uuid_re = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[1-5][0-9a-fA-F]{3}-[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12}$")

for entry in wid_map:
    if not isinstance(entry, dict):
        print("FAIL: wid_map entries must be objects", file=sys.stderr)
        sys.exit(1)
    task_id = entry.get("task_id")
    wid = entry.get("wid")
    if not isinstance(task_id, str) or not isinstance(wid, str):
        print("FAIL: invalid task_id or wid type", file=sys.stderr)
        sys.exit(1)
    task_ids.append(task_id)
    if not uuid_re.match(wid):
        print(f"FAIL: invalid uuid {wid}", file=sys.stderr)
        sys.exit(1)

task_ids_ok = set(task_ids) == set(expected) and len(task_ids) == len(expected)
if not task_ids_ok:
    print("FAIL: task_id set mismatch", file=sys.stderr)
    sys.exit(1)

print(f"TASK_COUNT={len(task_ids)}")
print("TASK_IDS_OK=true")
print("UUID_CHECK=PASS")
PY
)"; then
  printf "%s\n" "${output}"
  echo "RESULT=PASS"
  exit 0
else
  echo "RESULT=FAIL"
  exit 1
fi
