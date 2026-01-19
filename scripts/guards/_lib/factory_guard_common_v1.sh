#!/usr/bin/env bash

factory_path_is_ignored() {
  local path="$1"
  shift
  local ignore
  local normalized

  for ignore in "$@"; do
    if [ -z "${ignore}" ]; then
      continue
    fi
    normalized="${ignore%/}"
    if [ -z "${normalized}" ]; then
      normalized="${ignore}"
    fi
    case "${path}" in
      "${normalized}")
        return 0
        ;;
      "${normalized}"/*)
        return 0
        ;;
    esac
  done

  return 1
}

factory_status_strict_count() {
  local ignores=()
  local use_stdin=0

  while [ "$#" -gt 0 ]; do
    case "$1" in
      --ignore)
        ignores+=("$2")
        shift 2
        ;;
      --stdin)
        use_stdin=1
        shift
        ;;
      *)
        echo "ERROR: factory_status_strict_count unknown arg: $1" >&2
        return 2
        ;;
    esac
  done

  local porcelain
  if [ "${use_stdin}" -eq 1 ]; then
    porcelain="$(cat)"
  else
    if ! command -v git >/dev/null 2>&1; then
      echo "ERROR: git not available" >&2
      return 2
    fi
    porcelain="$(git status --porcelain)"
  fi

  local count=0
  local line
  local path
  while IFS= read -r line; do
    if [ -z "${line}" ]; then
      continue
    fi
    if [ "${#line}" -lt 4 ]; then
      continue
    fi
    path="${line:3}"
    if [[ "${path}" == *" -> "* ]]; then
      path="${path##* -> }"
    fi
    if factory_path_is_ignored "${path}" "${ignores[@]}"; then
      continue
    fi
    count=$((count + 1))
  done <<< "${porcelain}"

  echo "${count}"
}

factory_git_index_mode() {
  local path="$1"

  if ! command -v git >/dev/null 2>&1; then
    echo ""
    return 1
  fi

  local mode
  mode="$(git ls-files -s -- "${path}" 2>/dev/null | awk '{print $1}' | head -n 1)"
  if [ -n "${mode}" ]; then
    echo "${mode}"
    return 0
  fi

  echo ""
  return 1
}

factory_mode_is_executable() {
  local mode="$1"

  if [ "${mode}" = "100755" ]; then
    return 0
  fi

  return 1
}

factory_chmod_guards() {
  local guards=()
  local guard

  if [ "$#" -gt 0 ]; then
    guards=("$@")
  else
    for guard in scripts/guards/*.sh; do
      if [ -f "${guard}" ]; then
        guards+=("${guard}")
      fi
    done
  fi

  local updated=0
  local skipped=0
  local policy_available=0

  if declare -F mswea_guard_exec_bit_allowed >/dev/null 2>&1; then
    policy_available=1
  fi

  for guard in "${guards[@]}"; do
    case "${guard}" in
      scripts/guards/*.sh)
        ;;
      *)
        echo "CHMOD_SKIP_OUT_OF_SCOPE path=${guard}"
        skipped=$((skipped + 1))
        continue
        ;;
    esac

    if [ -x "${guard}" ]; then
      echo "CHMOD_SKIP_ALREADY_EXECUTABLE path=${guard}"
      skipped=$((skipped + 1))
      continue
    fi

    if [ "${policy_available}" -ne 1 ]; then
      echo "CHMOD_SKIP_POLICY_MISSING path=${guard}"
      skipped=$((skipped + 1))
      continue
    fi

    if mswea_guard_exec_bit_allowed "${guard}"; then
      if declare -F mswea_guard_exec_bit_apply >/dev/null 2>&1; then
        mswea_guard_exec_bit_apply "${guard}"
        echo "CHMOD_APPLIED path=${guard}"
        updated=$((updated + 1))
      else
        echo "CHMOD_SKIP_APPLY_MISSING path=${guard}"
        skipped=$((skipped + 1))
      fi
    else
      echo "CHMOD_SKIP_POLICY_DENY path=${guard}"
      skipped=$((skipped + 1))
    fi
  done

  echo "GUARD_EXEC_POLICY_APPLIED=${policy_available}"
  if [ "${updated}" -ne 0 ]; then
    echo "CHMOD_APPLIED=1"
  else
    echo "CHMOD_APPLIED=0"
  fi
  echo "CHMOD_UPDATED_COUNT=${updated}"
  echo "CHMOD_SKIPPED_COUNT=${skipped}"
}

factory_list_untracked() {
  local allowlist=()
  local use_stdin=0

  while [ "$#" -gt 0 ]; do
    case "$1" in
      --allow)
        allowlist+=("$2")
        shift 2
        ;;
      --stdin)
        use_stdin=1
        shift
        ;;
      *)
        echo "ERROR: factory_list_untracked unknown arg: $1" >&2
        return 2
        ;;
    esac
  done

  local porcelain
  if [ "${use_stdin}" -eq 1 ]; then
    porcelain="$(cat)"
  else
    if ! command -v git >/dev/null 2>&1; then
      echo "ERROR: git not available" >&2
      return 2
    fi
    porcelain="$(git status --porcelain)"
  fi

  local line
  local path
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
    if factory_path_is_ignored "${path}" "${allowlist[@]}"; then
      echo "UNTRACKED_ALLOWED path=${path}"
    else
      echo "UNTRACKED_FORBIDDEN path=${path}"
    fi
  done <<< "${porcelain}"
}
