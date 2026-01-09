#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-ROADMAP-R9-004"

policy="FAIL"
exit_code=1

rg -n "dag_gate_v1" scripts/guards/ns_ops_mswea_mainline_smoke_v1_run_all.sh >/dev/null
rg -n "dag_gate_v1" scripts/guards/ns_ops_mswea_mainline_docs_smoke_v1_run_all.sh >/dev/null

policy="PASS"
exit_code=0

echo "POLICY_MSWEA_ROADMAP_R9_004=${policy}"
echo "exit=${exit_code}"
exit "$exit_code"
