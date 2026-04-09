#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SSOT="${ROOT_DIR}/docs/mswea/contracts/w3_prompt_template_ssot_v1.md"

if [[ ! -f "${SSOT}" ]]; then
  echo "RESULT=FAIL reason=ssot_missing"
  exit 1
fi

required=(
  "target_file"
  "scope_lock"
  "G0"
  "G1"
  "G2"
  "G3"
  "evidence_requirements"
)

for token in "${required[@]}"; do
  if ! rg -n "${token}" "${SSOT}" >/dev/null 2>&1; then
    if ! grep -n "${token}" "${SSOT}" >/dev/null 2>&1; then
      echo "RESULT=FAIL reason=missing_${token}"
      exit 1
    fi
  fi
done

echo "RESULT=PASS"
