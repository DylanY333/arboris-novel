#!/usr/bin/env bash
set -euo pipefail

root_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${root_dir}"

set +e
./scripts/guards/mswea_factory_preflight_gate_v1_run_all.sh
preflight_exit=$?
set -e
echo "PRECHECK_FACTORY_PREFLIGHT_EXIT=${preflight_exit}"

mkdir -p docs/mswea/evidence

python3 scripts/tools/mswea_taskmap_reconciliation_v1.py \
  --evidence docs/mswea/evidence/taskmap_reconciliation_v1.json

echo "exit=0"
