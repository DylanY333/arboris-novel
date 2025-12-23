#!/usr/bin/env bash
set -euo pipefail
source scripts/gates/_gx_lib_v1.sh
must_on_main_and_clean

missing=()

command -v python >/dev/null 2>&1 || command -v python3 >/dev/null 2>&1 || missing+=("python")
command -v rg >/dev/null 2>&1 || missing+=("rg")
command -v pytest >/dev/null 2>&1 || missing+=("pytest")
# openspec CLI is optional globally; if your workflow requires it, keep it here.
command -v openspec >/dev/null 2>&1 || missing+=("openspec")

if [[ ${#missing[@]} -ne 0 ]]; then
  emit4 "GX-03" "Human(Environment)" "Install missing tools: ${missing[*]} (PATH); rerun" "EnvFix"
  exit 1
fi

echo "OK: tools present (python/rg/pytest/openspec)"
exit 0
