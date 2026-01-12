#!/usr/bin/env bash

mswea_guard_exec_bit_allowed() {
  local path="$1"

  case "$path" in
    scripts/guards/mswea_factory_*_v*_run_all.sh)
      return 0
      ;;
    *)
      return 1
      ;;
  esac
}

mswea_guard_exec_bit_apply() {
  local path="$1"

  if [[ "$path" == *[\*\?\[]* ]]; then
    echo "ERROR: glob chmod forbidden"
    return 1
  fi

  if ! mswea_guard_exec_bit_allowed "$path"; then
    echo "ERROR: exec bit path not allowed"
    return 1
  fi

  chmod +x "$path"
}
