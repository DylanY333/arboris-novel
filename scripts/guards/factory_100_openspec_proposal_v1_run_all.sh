#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-100-PROP-001"
echo "EVD-0=locate-agents"

change_id="add-factory-100-auto-fix-job-emitter"
proposal_path="openspec/changes/${change_id}/proposal.md"

policy="FAIL"
exit_code=1

agents_path=""
if command -v git >/dev/null 2>&1; then
  agents_path="$(git ls-files -- 'AGENTS.md' | head -n 1)"
fi
if [ -z "${agents_path}" ]; then
  agents_path="$(rg --files -g 'AGENTS.md' 2>/dev/null | head -n 1 || true)"
fi

if [ -z "${agents_path}" ]; then
  echo "EVD-1=agents-missing"
  echo "missing: AGENTS.md"
  exit "${exit_code}"
fi

echo "EVD-1=agents-found path=${agents_path}"

echo "EVD-2=agents-rule-check"
if ! rg -nF -- "Always open" "${agents_path}" >/dev/null 2>&1; then
  echo "missing: AGENTS.md OpenSpec gate rule"
  exit "${exit_code}"
fi
if ! rg -nF -- "openspec/AGENTS.md" "${agents_path}" >/dev/null 2>&1; then
  echo "missing: AGENTS.md OpenSpec gate rule path"
  exit "${exit_code}"
fi

echo "EVD-3=proposal-check"
if [ ! -f "${proposal_path}" ]; then
  echo "missing: ${proposal_path}"
  exit "${exit_code}"
fi

required_tokens=(
  "# Change: FACTORY-100 Auto Fix-Job Emitter v1"
  "## Scope"
  "## Dependencies"
  "## Acceptance"
  "## Governance"
  "codex_fix_jobs"
  "codex_job_packet_ssot_v1.md"
  "taskcard_renderer_ssot_v1.md"
  "CODEX_PASTE_REQUEST_FORBIDDEN"
)

for token in "${required_tokens[@]}"; do
  if rg -nF -- "${token}" "${proposal_path}" >/dev/null 2>&1; then
    :
  else
    echo "missing token: ${token}"
    exit "${exit_code}"
  fi
done

echo "EVD-4=openspec-validate-guard"
validate_guard=""
for candidate in scripts/guards/*openspec_validate*"${change_id}"*; do
  if [ -f "${candidate}" ]; then
    validate_guard="${candidate}"
    break
  fi
done

if [ -n "${validate_guard}" ]; then
  if "${validate_guard}"; then
    :
  else
    exit "${exit_code}"
  fi
fi

echo "EVD-5=success"
policy="PASS"
exit_code=0

echo "POLICY_FACTORY_100_OPENSPEC_PROPOSAL_V1=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
