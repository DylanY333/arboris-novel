#!/usr/bin/env bash
set -euo pipefail

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

echo "TASK_ID=FACTORY-045-IMPL-001"

policy="FAIL"
exit_code=1

if python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_factory_self_roadmap_import_v1.py; then
  tmp_factory="$(pwd)/.tmp_factory_045"
  tmp_repo="$(pwd)/.tmp_repo_045"
  rm -rf "${tmp_factory}" "${tmp_repo}"
  mkdir -p "${tmp_factory}" "${tmp_repo}/scripts/guards"
  printf '#!/usr/bin/env bash\n' > "${tmp_repo}/scripts/guards/mswea_factory_041_impl_001_v1_run_all.sh"

  output="$(python3 scripts/tools/mswea_factory_self_roadmap_import_v1.py --factory-root "${tmp_factory}" --repo-root "${tmp_repo}")"
  if printf '%s' "${output}" | rg -n "DRY_RUN=1" >/dev/null; then
    policy="PASS"
    exit_code=0
  fi
fi

echo "POLICY_FACTORY_045_IMPL_001=${policy}"
echo "exit=${exit_code}"
exit "${exit_code}"
