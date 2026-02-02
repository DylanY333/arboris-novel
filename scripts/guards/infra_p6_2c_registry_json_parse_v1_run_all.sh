#!/usr/bin/env bash
set -euo pipefail

echo "START"

registry_path="docs/mswea/contracts/mechanization_registry_ssot_v1.md"
if [ ! -f "$registry_path" ]; then
  echo "RESULT=FAIL"
  exit 1
fi

if python3 - <<'PY'
from __future__ import annotations
from pathlib import Path
import json
import re
import sys

path = Path("docs/mswea/contracts/mechanization_registry_ssot_v1.md")
text = path.read_text(encoding="utf-8")
match = re.search(r"```json\s*(.*?)\s*```", text, re.DOTALL)
if not match:
    sys.exit(1)
content = match.group(1).strip()
try:
    json.loads(content)
except json.JSONDecodeError:
    sys.exit(1)
PY
then
  echo "REGISTRY_JSON_OK=1"
  echo "REGISTRY_JSON_PARSE_OK=1"
  echo "RESULT=PASS"
  exit 0
else
  echo "RESULT=FAIL"
  exit 1
fi
