#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

status_lines="$(git -C "${ROOT}" status --porcelain)"
ignored_path="data/snapshots/"
ignored_lines="$(printf '%s\n' "${status_lines}" | rg -n "^\\?\\? ${ignored_path}" || true)"
ignored_count="$(printf '%s\n' "${ignored_lines}" | sed '/^$/d' | wc -l | tr -d ' ')"
filtered_lines="$(printf '%s\n' "${status_lines}" | rg -n "^\\?\\? ${ignored_path}" -v || true)"
changed_count="$(printf '%s\n' "${filtered_lines}" | sed '/^$/d' | wc -l | tr -d ' ')"
echo "IGNORED_PATH=${ignored_path}"
echo "IGNORED_COUNT=${ignored_count}"
echo "CHANGED_COUNT_STRICT=${changed_count}"
if [[ "${changed_count}" -eq 4 ]]; then
  echo "EVD-0=PASS changed_count=${changed_count}"
else
  echo "EVD-0=FAIL changed_count=${changed_count}"
  echo "RESULT=FAIL"
  exit 1
fi

ghost_base="mswea_factory_seal_request_consumer_v1"
ghost_pattern="${ghost_base}.py"
ghost_hits="$(rg -n "${ghost_pattern}" -S "${ROOT}" || true)"
ghost_count="$(printf '%s\n' "${ghost_hits}" | sed '/^$/d' | wc -l | tr -d ' ')"
if [[ "${ghost_count}" -eq 0 ]]; then
  echo "EVD-1=PASS ghost_reference_count=${ghost_count}"
else
  echo "EVD-1=FAIL ghost_reference_count=${ghost_count}"
  echo "${ghost_hits}"
  echo "RESULT=FAIL"
  exit 1
fi

canonical_path="scripts/tools/mswea_factory_seal_gate_orchestrator_v1.py"
if [[ -f "${ROOT}/${canonical_path}" ]]; then
  echo "EVD-2=PASS canonical_entry_exists=${canonical_path}"
else
  echo "EVD-2=FAIL canonical_entry_missing=${canonical_path}"
  echo "RESULT=FAIL"
  exit 1
fi

runbook_path="docs/mswea/ops/seal_request_consumer_entry_runbook_v1.md"
if rg -n "${canonical_path}" -S "${ROOT}/${runbook_path}" >/dev/null; then
  echo "EVD-3=PASS runbook_contains_canonical_entry=1"
else
  echo "EVD-3=FAIL runbook_contains_canonical_entry=0"
  echo "RESULT=FAIL"
  exit 1
fi

echo "RESULT=PASS"
