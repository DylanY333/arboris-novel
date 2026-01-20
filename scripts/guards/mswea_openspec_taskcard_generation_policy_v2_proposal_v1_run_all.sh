#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=P0-RENDER-002R-PROP"

change_id="add-taskcard-generation-policy-v2"
proposal_path="openspec/changes/${change_id}/proposal.md"

policy="FAIL"
exit_code=1

echo "EVD-1=proposal-path"
if [ ! -f "${proposal_path}" ]; then
  echo "missing: ${proposal_path}"
  exit "${exit_code}"
fi

echo "EVD-2=required-tokens"
required_tokens=(
  "# Change: TaskCard Generation Policy v2 Bootstrap + PM Backlog Block"
  "## Scope"
  "## Dependencies"
  "## Acceptance"
  "## Non-goals"
  "openspec/AGENTS.md"
  "docs/mswea/contracts/taskcard_renderer_ssot_v1.md"
  "mswea-factory-v2.7-taskmap-reconciliation-gate-v1"
  "./scripts/guards/mswea_taskmap_reconciliation_v1_run_all.sh"
  "docs/mswea/evidence/taskmap_reconciliation_v1.json"
  "docs/mswea/contracts/taskcard_renderer_generation_policy_v2.md"
  "scripts/guards/mswea_taskcard_generation_policy_v2_run_all.sh"
  "tools/mswea/tests/test_taskcard_generation_policy_v2.py"
  "docs/mswea/research/P0-RENDER-002.github_search.md"
)

for token in "${required_tokens[@]}"; do
  if rg -nF -- "${token}" "${proposal_path}" >/dev/null 2>&1; then
    :
  else
    echo "missing token: ${token}"
    exit "${exit_code}"
  fi
done

echo "EVD-3=success"
policy="PASS"
exit_code=0

echo "POLICY_MSWEA_OPENSPEC_TASKCARD_GENERATION_POLICY_V2_PROPOSAL_V1=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
