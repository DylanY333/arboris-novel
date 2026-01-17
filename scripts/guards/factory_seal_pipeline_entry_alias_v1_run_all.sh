#!/bin/bash
set -euo pipefail

alias_path="scripts/tools/mswea_factory_seal_pipeline_entry_alias_v1.py"
delegate_path="scripts/tools/mswea_factory_seal_gate_orchestrator_v1.py"
runbook_path="docs/mswea/ops/seal_pipeline_entry_alias_runbook_v1.md"
ghost_ref_base="mswea_factory_seal_request_consumer_v1"
ghost_ref="${ghost_ref_base}.py"

if [ ! -f "${alias_path}" ]; then
  echo "ALIAS_MISSING=1"
  exit 1
fi

if ! python3 "${alias_path}" --help >/dev/null 2>&1; then
  echo "ALIAS_NOT_EXECUTABLE=1"
  exit 1
fi

if [ ! -f "${delegate_path}" ]; then
  echo "DELEGATE_MISSING=1"
  exit 1
fi

if ! rg -n --fixed-strings "${delegate_path}" "${alias_path}" >/dev/null; then
  echo "ALIAS_DELEGATE_MISMATCH=1"
  exit 1
fi

if [ ! -f "${runbook_path}" ]; then
  echo "RUNBOOK_MISSING=1"
  exit 1
fi

if ! rg -n --fixed-strings "${alias_path}" "${runbook_path}" >/dev/null; then
  echo "RUNBOOK_CANONICAL_ENTRY_MISSING=1"
  exit 1
fi

if rg -n --fixed-strings "${ghost_ref}" . >/dev/null; then
  echo "GHOST_CONSUMER_REF_FOUND=1"
  exit 1
fi

echo "SEAL_PIPELINE_ENTRY_ALIAS_OK=1"
