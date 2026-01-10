#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=MSWEA-FACTORY-016"

policy="FAIL"
exit_code=1

tmp_pack="$(pwd)/.tmp_template_pack"
tmp_factory="$(pwd)/.tmp_factory_template"
cleanup() {
  rm -rf "${tmp_pack}" "${tmp_factory}"
}
trap cleanup EXIT

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_template_pack_v1.py; then
  mkdir -p "${tmp_pack}"
  if python3 scripts/tools/mswea_factory_template_pack_v1.py export --out "${tmp_pack}" \
    | rg -n "TEMPLATE_PACK_VERSION=v1|EXPORT_OK=1" >/dev/null; then
    if python3 scripts/tools/mswea_factory_template_pack_v1.py import --in "${tmp_pack}" --factory-root "${tmp_factory}" \
      | rg -n "TEMPLATE_PACK_VERSION=v1|IMPORT_OK=1" >/dev/null; then
      if [[ -f "${tmp_factory}/registry.json" ]]; then
        policy="PASS"
        exit_code=0
      fi
    fi
  fi
fi

echo "POLICY_MSWEA_FACTORY_016=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
