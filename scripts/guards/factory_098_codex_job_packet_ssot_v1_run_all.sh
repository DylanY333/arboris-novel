#!/usr/bin/env bash
set -euo pipefail

if [ -f scripts/guards/_lib/mswea_guard_preamble_v1.sh ]; then
  # shellcheck source=/dev/null
  source scripts/guards/_lib/mswea_guard_preamble_v1.sh
fi

echo "=== FACTORY-098 | RUN_ALL ==="

task_id="FACTORY-098-SSOT-001"
ssot_path="docs/mswea/contracts/codex_job_packet_ssot_v1.md"
research_path="docs/mswea/research/FACTORY-098.github_search.md"

fail=0

echo "EVD-0: presence"
if [ ! -f "${ssot_path}" ]; then
  echo "MISSING_SSOT=${ssot_path}"
  fail=1
else
  echo "SSOT_PATH=${ssot_path}"
fi
if [ ! -f "${research_path}" ]; then
  echo "MISSING_RESEARCH=${research_path}"
  fail=1
else
  echo "RESEARCH_PATH=${research_path}"
fi

echo "EVD-1: ssot-required-tokens"
required_tokens=(
  "schema_version"
  "job_id"
  "task_id"
  "request_id"
  "status"
  "PENDING"
  "RUNNING"
  "DONE"
  "FAIL"
  "RETRY"
  "DEAD"
  "decision_inbox/codex_jobs/"
  "decision_outbox/receipts/"
  "artifacts/logs/codex_jobs/"
  "artifacts/codex_jobs/"
  "dead_letter"
  "Reference Mapping"
)
missing=0
for needle in "${required_tokens[@]}"; do
  if ! rg -n -F "${needle}" "${ssot_path}" >/dev/null; then
    echo "MISSING_TOKEN=${needle}"
    missing=$((missing + 1))
  fi
done
if [ "${missing}" -ne 0 ]; then
  fail=1
fi

echo "EVD-2: research-minimum"
query_tokens=(
  "job packet schema json agent"
  "worker receipt protocol json"
  "dead letter queue folder json"
  "task runner job spec receipt"
)
for needle in "${query_tokens[@]}"; do
  if ! rg -n -F "${needle}" "${research_path}" >/dev/null; then
    echo "MISSING_QUERY=${needle}"
    fail=1
  fi
done
repo_count="$(rg -c "^- Repo:" "${research_path}" 2>/dev/null || true)"
repo_count="${repo_count:-0}"
if [ "${repo_count}" -lt 3 ]; then
  echo "REPO_COUNT_TOO_LOW=${repo_count}"
  fail=1
else
  echo "REPO_COUNT=${repo_count}"
fi

echo "TASK_ID=${task_id}"
if [ "${fail}" -eq 0 ]; then
  echo "POLICY_FACTORY_098_SSOT=PASS"
  echo "exit=0"
  exit 0
fi

echo "POLICY_FACTORY_098_SSOT=FAIL"
echo "exit=1"
exit 1
