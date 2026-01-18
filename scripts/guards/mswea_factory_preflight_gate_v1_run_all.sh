#!/usr/bin/env bash
set -euo pipefail

if [ -f scripts/guards/_lib/mswea_guard_preamble_v1.sh ]; then
  # shellcheck source=/dev/null
  source scripts/guards/_lib/mswea_guard_preamble_v1.sh
fi

if [ -f scripts/guards/_lib/exec_bit_policy.sh ]; then
  # shellcheck source=/dev/null
  source scripts/guards/_lib/exec_bit_policy.sh
fi

if [ -f scripts/guards/_lib/factory_guard_common_v1.sh ]; then
  # shellcheck source=/dev/null
  source scripts/guards/_lib/factory_guard_common_v1.sh
else
  echo "MISSING_LIB=scripts/guards/_lib/factory_guard_common_v1.sh"
  exit 1
fi

echo "=== FACTORY-PREFLIGHT-GATE-V1 | RUN_ALL ==="

allowlist=(
  "data/snapshots/"
)
bootstrap_allowlist=(
  "docs/mswea/ops/factory_preflight_gate_v1_runbook.md"
  "scripts/guards/_lib/factory_guard_common_v1.sh"
  "scripts/guards/mswea_factory_preflight_gate_v1_run_all.sh"
  "tools/mswea/tests/test_factory_preflight_gate_v1.py"
)

fail=0
bootstrap_mode=0
staged_mode=0

echo "EVD-0=guard-chmod"
factory_chmod_guards "scripts/guards/mswea_factory_preflight_gate_v1_run_all.sh"

echo "EVD-1=workspace-status-porcelain"
porcelain="$(git status --porcelain)"
printf "%s\n" "${porcelain}"

path_in_bootstrap_allowlist() {
  local candidate="$1"
  local allowed

  for allowed in "${bootstrap_allowlist[@]}"; do
    if [ "${candidate}" = "${allowed}" ]; then
      return 0
    fi
  done

  return 1
}

untracked_paths=()
while IFS= read -r line; do
  if [ "${#line}" -lt 4 ]; then
    continue
  fi
  if [ "${line:0:2}" != "??" ]; then
    continue
  fi
  path="${line:3}"
  if [[ "${path}" == *" -> "* ]]; then
    path="${path##* -> }"
  fi
  untracked_paths+=("${path}")
done <<< "${porcelain}"

if [ "${#untracked_paths[@]}" -eq "${#bootstrap_allowlist[@]}" ]; then
  bootstrap_mode=1
  for path in "${untracked_paths[@]}"; do
    if ! path_in_bootstrap_allowlist "${path}"; then
      bootstrap_mode=0
      break
    fi
  done
  if [ "${bootstrap_mode}" -eq 1 ]; then
    for path in "${bootstrap_allowlist[@]}"; do
      found=0
      for candidate in "${untracked_paths[@]}"; do
        if [ "${candidate}" = "${path}" ]; then
          found=1
          break
        fi
      done
      if [ "${found}" -ne 1 ]; then
        bootstrap_mode=0
        break
      fi
    done
  fi
fi

if [ "${bootstrap_mode}" -eq 1 ]; then
  echo "BOOTSTRAP_ALLOWLIST=ON"
else
  echo "BOOTSTRAP_ALLOWLIST=OFF"
fi

staged_changes_count=0
while IFS= read -r line; do
  if [ "${#line}" -lt 2 ]; then
    continue
  fi
  staged_flag="${line:0:1}"
  if [ "${staged_flag}" = "?" ] || [ "${staged_flag}" = " " ]; then
    continue
  fi
  staged_changes_count=$((staged_changes_count + 1))
done <<< "${porcelain}"

if [ "${staged_changes_count}" -gt 0 ]; then
  staged_mode=1
fi

echo "STAGED_CHANGES_COUNT=${staged_changes_count}"
if [ "${staged_mode}" -eq 1 ]; then
  echo "STAGED_MODE=ON"
else
  echo "STAGED_MODE=OFF"
fi

echo "EVD-2=strict-count"
strict_ignores=("${allowlist[@]}")
if [ "${bootstrap_mode}" -eq 1 ]; then
  strict_ignores+=("${bootstrap_allowlist[@]}")
fi
strict_args=(--stdin)
for ignore in "${strict_ignores[@]}"; do
  strict_args+=(--ignore "${ignore}")
done
strict_count="$(printf "%s\n" "${porcelain}" | factory_status_strict_count "${strict_args[@]}")"
echo "STRICT_COUNT=${strict_count}"
if [ "${staged_mode}" -eq 1 ]; then
  echo "STRICT_COUNT_STATUS=PASS"
else
  if [ "${strict_count}" -ne 0 ]; then
    echo "STRICT_COUNT_STATUS=FAIL"
    fail=1
  else
    echo "STRICT_COUNT_STATUS=PASS"
  fi
fi

echo "EVD-3=untracked-classify"
untracked_allowlist=("${allowlist[@]}")
if [ "${bootstrap_mode}" -eq 1 ]; then
  untracked_allowlist+=("${bootstrap_allowlist[@]}")
fi
untracked_args=(--stdin)
for allow in "${untracked_allowlist[@]}"; do
  untracked_args+=(--allow "${allow}")
done
untracked_report="$(printf "%s\n" "${porcelain}" | factory_list_untracked "${untracked_args[@]}")"
if [ -n "${untracked_report}" ]; then
  echo "${untracked_report}"
fi
allowed_count="$(printf "%s\n" "${untracked_report}" | grep -c '^UNTRACKED_ALLOWED' || true)"
forbidden_count="$(printf "%s\n" "${untracked_report}" | grep -c '^UNTRACKED_FORBIDDEN' || true)"
echo "UNTRACKED_ALLOWED_COUNT=${allowed_count}"
if [ "${forbidden_count}" -ne 0 ]; then
  echo "UNTRACKED_FORBIDDEN_COUNT=${forbidden_count}"
  fail=1
else
  echo "UNTRACKED_FORBIDDEN_COUNT=0"
fi

echo "EVD-4=final"
if [ "${fail}" -eq 0 ]; then
  echo "FACTORY_PREFLIGHT_GATE_V1=PASS"
  echo "exit=0"
  exit 0
fi

echo "FACTORY_PREFLIGHT_GATE_V1=FAIL"
echo "exit=1"
exit 1
