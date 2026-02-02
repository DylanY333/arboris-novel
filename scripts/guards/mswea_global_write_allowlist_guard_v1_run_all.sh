#!/usr/bin/env bash
set -euo pipefail
shopt -s extglob

source scripts/guards/_lib/mswea_guard_preamble_v1.sh

TASK_ID="MSWEA-P1-WRITE-ALLOWLIST-001"
POLICY_ID="POLICY_MSWEA_P1_GLOBAL_WRITE_ALLOWLIST_001"
DOC_PATH="docs/mswea/contracts/global_write_allowlist_ssot_v1.md"
PASS_TOKEN="RESULT=PASS"
FAIL_TOKEN="RESULT=FAIL"

repo_allowlist_patterns=(
  "docs/mswea/contracts/*_ssot_*.md"
  "scripts/guards/_lib/*.sh"
  "scripts/guards/*_guard_*"
  "scripts/guards/*write*allowlist*.sh"
  "scripts/tools/plane_pull/*.sh"
)

factory_allowlist_patterns=(
  "factory_root/state/**"
  "factory_root/logs/**"
  "factory_root/receipts/**"
  "factory_root/dashboards/**"
)

system_allowlist_patterns=(
  "$HOME/Library/LaunchAgents/**"
)

scratch_allowlist_patterns=(
  "/tmp/close-loop-output/**"
  "/tmp/close-loop-evidence/**"
  "/tmp/close-loop-smoke-evidence/**"
)

blocked_patterns=(
  "**/novel_system/**"
  "**/Novel/**"
  "**/mswea_runner_surface/**"
  "**/*secret*"
  "**/*token*"
)

fail() {
  local reason="${1:-unspecified}"
  echo "TASK_ID=${TASK_ID}"
  echo "${POLICY_ID}=FAIL"
  echo "REASON=${reason}"
  echo "${FAIL_TOKEN}"
  exit 1
}

pass() {
  echo "TASK_ID=${TASK_ID}"
  echo "${POLICY_ID}=PASS"
  echo "${PASS_TOKEN}"
  exit 0
}

require_inputs() {
  local input_path="${1:-}"
  [[ -n "${input_path}" ]] || fail "missing_input_arg"
  [[ -f "${input_path}" ]] || fail "input_not_found:${input_path}"
}

collect_paths() {
  local src="$1"
  if grep -q "^diff --git " "${src}" 2>/dev/null; then
    awk '
      /^diff --git a\// {
        a=$3; b=$4;
        sub(/^a\//,"",a); sub(/^b\//,"",b);
        if (a != "/dev/null") print a;
        if (b != "/dev/null") print b;
      }
    ' "${src}" | sort -u
  else
    cat "${src}"
  fi
}

normalize_repo_path() {
  local raw="$1"
  # strip leading repo root if present
  if [[ "${repo_root}" != "UNKNOWN" && "$raw" == "${repo_root}/"* ]]; then
    raw="${raw#${repo_root}/}"
  fi
  # drop leading ./ segments
  while [[ "$raw" == ./* ]]; do
    raw="${raw#./}"
  done
  echo "${raw}"
}

is_match() {
  local path="$1"; shift
  local -a patterns=("$@")
  local pat
  for pat in "${patterns[@]}"; do
    if [[ "$path" == $pat ]]; then
      return 0
    fi
  done
  return 1
}

is_blocked() {
  local path="$1"
  is_match "$path" "${blocked_patterns[@]}"
}

path_domain() {
  local path="$1"
  if [[ "$path" == /* ]]; then
    if [[ "$path" == /tmp/close-loop-* ]]; then
      echo "scratch"
      return
    fi
    if [[ "$path" == "$HOME/Library/LaunchAgents/"* ]]; then
      echo "system"
      return
    fi
    if [[ "${repo_root}" != "UNKNOWN" && "$path" == "${repo_root}/"* ]]; then
      echo "repo"
      return
    fi
    echo "absolute-outside"
    return
  fi

  case "$path" in
    factory_root/*) echo "factory" ;;
    *) echo "repo" ;;
  esac
}

require_inputs "${1:-}"
paths="$(collect_paths "$1")"

[[ -n "$paths" ]] || fail "empty_path_set"
[[ -f "${DOC_PATH}" ]] || fail "missing_ssot_doc"

while IFS= read -r raw_path; do
  [[ -z "$raw_path" ]] && continue

  normalized="$(normalize_repo_path "$raw_path")"

  if is_blocked "$normalized"; then
    fail "blocked:${raw_path}"
  fi

  domain="$(path_domain "$normalized")"
  case "$domain" in
    repo)
      if ! is_match "$normalized" "${repo_allowlist_patterns[@]}"; then
        fail "repo_not_allowed:${raw_path}"
      fi
      ;;
    factory)
      if ! is_match "$normalized" "${factory_allowlist_patterns[@]}"; then
        fail "factory_not_allowed:${raw_path}"
      fi
      ;;
    scratch)
      if ! is_match "$normalized" "${scratch_allowlist_patterns[@]}"; then
        fail "scratch_not_allowed:${raw_path}"
      fi
      ;;
    system)
      if ! is_match "$normalized" "${system_allowlist_patterns[@]}"; then
        fail "system_not_allowed:${raw_path}"
      fi
      ;;
    absolute-outside)
      fail "outside_repo_and_unclassified:${raw_path}"
      ;;
    *)
      fail "unknown_domain:${raw_path}"
      ;;
  esac
done <<<"$paths"

pass
