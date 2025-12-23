#!/usr/bin/env bash
set -euo pipefail
source scripts/gates/_gx_lib_v1.sh
must_on_main_and_clean

SSOT="openspec/specs/system/pytest_addopts_policy_v1.md"

# Detect env var pollution (always fail)
if [[ -n "${PYTEST_ADDOPTS:-}" ]]; then
  emit4 "GX-05" "Builder+Human(Environment)" "Unset PYTEST_ADDOPTS (or run pytest -o addopts=); rerun guard" "CIConfigFix"
  exit 1
fi

# Detect repo-level addopts in pytest.ini; allowed only with SSOT token.
if [[ -f pytest.ini ]]; then
  if rg -n "^[[:space:]]*addopts[[:space:]]*=" pytest.ini >/dev/null 2>&1; then
    if [[ ! -f "$SSOT" ]]; then
      emit4 "GX-05" "Architect" "pytest.ini addopts present but SSOT missing: ${SSOT}" "CIConfigFix"
      exit 1
    fi
    if ! rg -n "^ALLOW_PYTEST_INI_ADDOPTS:[[:space:]]*YES[[:space:]]*$" "$SSOT" >/dev/null 2>&1; then
      emit4 "GX-05" "Architect" "pytest.ini addopts present but SSOT does not allow it" "CIConfigFix"
      exit 1
    fi
    echo "OK: pytest.ini addopts allowed by SSOT"
    exit 0
  fi
fi

echo "OK: pytest env/policy not polluted"
exit 0
