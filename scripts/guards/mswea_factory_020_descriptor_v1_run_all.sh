#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-020-IMPL-001"

policy="FAIL"
exit_code=1

tmp_dir="$(pwd)/.tmp_descriptor"
cleanup() {
  rm -rf "${tmp_dir}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_descriptor_schema_v1.py \
  && python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_descriptor_compile_v1.py; then
  mkdir -p "${tmp_dir}"
  cat > "${tmp_dir}/descriptor.json" <<'JSON'
{
  "descriptor_id": "desc-1",
  "source_agent": "codex",
  "task_id": "FACTORY-020",
  "intent_summary": "compile descriptor",
  "execution_class": "test",
  "risk_level": "low",
  "constraints": {
    "allowed_branches": ["task/next"],
    "apply_window": "utc"
  },
  "content_hash": "abc123"
}
JSON

  if python3 scripts/tools/mswea_descriptor_compile_v1.py \
    --descriptor "${tmp_dir}/descriptor.json" \
    --out-dir "${tmp_dir}/out" \
    | rg -n "PLAN_VERSION=v1|PLAN_RESULT=PASS|PLAN_CLASS=test" >/dev/null; then
    if [[ -f "${tmp_dir}/out/plan.json" && -f "${tmp_dir}/out/plan.md" ]]; then
      policy="PASS"
      exit_code=0
    fi
  fi
fi

echo "POLICY_FACTORY_020=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
