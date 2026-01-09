#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd "${script_dir}/../.." && pwd)"

source "${repo_root}/scripts/guards/_lib/mswea_guard_preamble_v1.sh"

task_id="MSWEA-DEV-ENV-HARDENING-SSOT-001"
ssot_path="${repo_root}/docs/mswea/ops/dev_environment_hardening_ssot_v1.md"

echo "TASK_ID=${task_id}"

missing=0

if [ ! -f "${ssot_path}" ]; then
  echo "SSOT_MISSING=${ssot_path}"
  missing=1
fi

required_markers=(
  "MSWEA-DEV-ENV-HARDENING-SSOT-001"
  "Terminal > Integrated > Shell Integration: Enabled => MUST be false"
  "Python > Terminal > Shell Integration: Enabled (Preview) => MUST be false"
  "Terminal > Integrated > Shell Integration: Decorations Enabled => MUST be none"
  "Terminal > Integrated > Shell Integration: Environment Reporting => MUST be false"
  "Terminal > Integrated > Suggest: Enabled => MUST be false"
  "\"terminal.integrated.shellIntegration.enabled\": false"
  "\"terminal.integrated.shellIntegration.decorationsEnabled\": \"none\""
  "\"terminal.integrated.shellIntegration.environmentReporting\": false"
  "\"terminal.integrated.suggest.enabled\": false"
  "\"python.terminal.shellIntegration.enabled\": false"
)

if [ -f "${ssot_path}" ]; then
  for marker in "${required_markers[@]}"; do
    if ! rg -Fq -- "${marker}" "${ssot_path}"; then
      echo "SSOT_MISSING_MARKER=${marker}"
      missing=1
    fi
  done
fi

if [ "${missing}" -ne 0 ]; then
  echo "POLICY_MSWEA_DEV_ENV_HARDENING_SSOT_001=FAIL"
  echo "exit=1"
  exit 1
fi

echo "POLICY_MSWEA_DEV_ENV_HARDENING_SSOT_001=PASS"
echo "exit=0"
exit 0
