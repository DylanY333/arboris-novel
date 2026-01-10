#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-026-IMPL-001"

policy="FAIL"
exit_code=1

tmp_factory="$(pwd)/.tmp_factory"
cleanup() {
  rm -rf "${tmp_factory}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_dag_export_v1.py; then
  mkdir -p "${tmp_factory}"
  cat > "${tmp_factory}/roadmap_snapshot_v1.json" <<'JSON'
{
  "tasks": [
    {"task_id": "FACTORY-019", "depends_on": []},
    {"task_id": "FACTORY-020", "depends_on": ["FACTORY-019"]}
  ]
}
JSON
  output="$(python3 scripts/tools/mswea_factory_dag_export_v1.py --factory-root "${tmp_factory}")"
  dag_path="${tmp_factory}/dashboards/factory_dag_graph_v1.md"
  if printf '%s' "${output}" | rg -n "DAG_EXPORT_VERSION=v1" >/dev/null; then
    if [[ -f "${dag_path}" ]]; then
      if rg -n "graph TD" "${dag_path}" >/dev/null && rg -n "FACTORY-019 --> FACTORY-020" "${dag_path}" >/dev/null; then
        policy="PASS"
        exit_code=0
      fi
    fi
  fi
fi

echo "POLICY_FACTORY_026=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
