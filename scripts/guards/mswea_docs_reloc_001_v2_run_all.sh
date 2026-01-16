#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
TASK_ID="MSWEA-DOCS-RELOC-001v2"
REPORT_DIR="${ROOT}/artifacts/mswea"
REPORT_PATH="${REPORT_DIR}/docs_reloc_001_report.md"

cd "${ROOT}"

./scripts/guards/mswea_workspace_roots_guard_v1_run_all.sh
./scripts/guards/mswea_legacy_boundary_guard_v1_run_all.sh

mkdir -p "${REPORT_DIR}"

name_hits=$(rg --files -g '*mswea*.md' docs --glob '!docs/mswea/**' || true)
content_hits=$(rg -l "MSWEA-|CANONICAL_MSWEA_ROOT|mswea-gov-" docs -g '*.md' --glob '!docs/mswea/**' || true)

outside_docs=$(printf "%s\n%s\n" "${name_hits}" "${content_hits}" | sed '/^$/d' | sort -u)

checklist_expected='docs/mswea/standards/mswea_review_checklist_v1.md'
checklist_actual=$(rg -n "mswea_review_checklist_v1\.md" scripts/ci/mswea_060_review_lint_v1.py || true)

{
  echo "# MSWEA Docs Relocation Report"
  echo
  echo "TASK_ID=${TASK_ID}"
  echo
  echo "## Detection Rule"
  echo "- filename contains 'mswea' OR content contains 'MSWEA-' OR 'CANONICAL_MSWEA_ROOT' OR 'mswea-gov-'"
  echo
  echo "## MSWEA-Owned Docs Outside docs/mswea"
  if [[ -n "${outside_docs}" ]]; then
    printf '%s\n' "${outside_docs}" | sed 's/^/- /'
  else
    echo "- (none)"
  fi
  echo
  echo "## Ambiguous"
  echo "- (none)"
  echo
  echo "## Checklist Reference"
  echo "- expected: ${checklist_expected}"
  if [[ -n "${checklist_actual}" ]]; then
    echo "- actual: ${checklist_actual}"
  else
    echo "- actual: (not found)"
  fi
} > "${REPORT_PATH}"

policy="PASS"
if [[ -n "${outside_docs}" ]]; then
  policy="FAIL"
fi

if ! rg -n "${checklist_expected}" scripts/ci/mswea_060_review_lint_v1.py >/dev/null 2>&1; then
  policy="FAIL"
fi

echo "TASK_ID=${TASK_ID}"
echo "POLICY_MSWEA_DOCS_RELOC_001V2=${policy}"
if [[ "${policy}" != "PASS" ]]; then
  echo "exit=1"
  exit 1
fi

echo "exit=0"
