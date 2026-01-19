#!/usr/bin/env bash
set -euo pipefail

if [ -f scripts/guards/_lib/mswea_guard_preamble_v1.sh ]; then
  # shellcheck source=/dev/null
  source scripts/guards/_lib/mswea_guard_preamble_v1.sh
fi

if [ -f scripts/guards/_lib/factory_guard_common_v1.sh ]; then
  # shellcheck source=/dev/null
  source scripts/guards/_lib/factory_guard_common_v1.sh
else
  echo "MISSING_LIB=scripts/guards/_lib/factory_guard_common_v1.sh"
  echo "RESULT=FAIL"
  exit 1
fi

echo "=== MSWEA-EXECBIT-GATE-V1 | RUN_ALL ==="

echo "EVD-0=staged-list"

staged_paths=()
while IFS= read -r path; do
  if [[ "${path}" == scripts/guards/*.sh && "${path}" != scripts/guards/*/* ]]; then
    staged_paths+=("${path}")
  fi
done < <(git diff --cached --name-only --diff-filter=AM)

if [ "${#staged_paths[@]}" -gt 0 ]; then
  sorted_paths=()
  while IFS= read -r path; do
    sorted_paths+=("${path}")
  done < <(printf "%s\n" "${staged_paths[@]}" | LC_ALL=C sort)
  staged_paths=("${sorted_paths[@]}")
fi

if [ "${#staged_paths[@]}" -eq 0 ]; then
  echo "STAGED_GUARD_COUNT=0"
else
  for path in "${staged_paths[@]}"; do
    echo "STAGED_GUARD path=${path}"
  done
  echo "STAGED_GUARD_COUNT=${#staged_paths[@]}"
fi

echo "EVD-1=guard-mode-check"

non_exec=()
for path in "${staged_paths[@]}"; do
  mode="$(factory_git_index_mode "${path}" || true)"
  if [ -z "${mode}" ]; then
    echo "GUARD_MODE path=${path} mode=UNKNOWN"
    non_exec+=("${path}")
    continue
  fi
  echo "GUARD_MODE path=${path} mode=${mode}"
  if ! factory_mode_is_executable "${mode}"; then
    non_exec+=("${path}")
  fi
done

echo "NON_EXEC_GUARD_COUNT=${#non_exec[@]}"

echo "EVD-2=fix-suggestion"
if [ "${#non_exec[@]}" -eq 0 ]; then
  echo "FIX_SUGGESTION=NONE"
else
  for path in "${non_exec[@]}"; do
    echo "FIX_PRIMARY=git update-index --chmod=+x ${path}"
    echo "FIX_FALLBACK=chmod +x ${path} && git add ${path}"
  done
fi

if [ "${#non_exec[@]}" -eq 0 ]; then
  echo "RESULT=PASS"
  exit 0
fi

echo "RESULT=FAIL"
exit 1
