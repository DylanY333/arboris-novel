#!/usr/bin/env bash
set -euo pipefail

readonly GITNEXUS_VERSION_DEFAULT="1.4.1"
readonly NODE_VERSION_DEFAULT="v22.16.0"

usage() {
  cat <<'EOF'
Usage:
  gitnexus_enablement_entry_v1.sh bootstrap [repo_root]
  gitnexus_enablement_entry_v1.sh status [repo_root]
  gitnexus_enablement_entry_v1.sh analyze [repo_root] [--force]
  gitnexus_enablement_entry_v1.sh list
  gitnexus_enablement_entry_v1.sh clean [repo_root] [--force]
  gitnexus_enablement_entry_v1.sh query <search_query> [--repo <repo_name>] [--limit <n>]
  gitnexus_enablement_entry_v1.sh context [symbol_name] [--repo <repo_name>]
  gitnexus_enablement_entry_v1.sh impact <target> [--repo <repo_name>] [--direction upstream|downstream] [--depth <n>]

Environment overrides:
  GITNEXUS_VERSION
  GITNEXUS_NODE_VERSION
  GITNEXUS_NODE_BIN_ROOT
  GITNEXUS_INSTALL_ROOT
  GITNEXUS_NPM_CACHE
  GITNEXUS_CPLUS_INCLUDE_PATH
EOF
}

log() {
  printf '[gitnexus-enable] %s\n' "$*"
}

die() {
  printf '[gitnexus-enable] ERROR: %s\n' "$*" >&2
  exit 1
}

resolve_repo_root() {
  local candidate="${1:-$PWD}"
  (
    cd "$candidate" &&
    git rev-parse --show-toplevel
  )
}

_gitnexus_cleanup_repo_root=""
_gitnexus_cleanup_snapshot_dir=""

cleanup_side_effects() {
  if [ -n "${_gitnexus_cleanup_repo_root}" ] && [ -n "${_gitnexus_cleanup_snapshot_dir}" ] && [ -d "${_gitnexus_cleanup_snapshot_dir}" ]; then
    restore_side_effects "${_gitnexus_cleanup_repo_root}" "${_gitnexus_cleanup_snapshot_dir}"
    rm -rf "${_gitnexus_cleanup_snapshot_dir}"
  fi
}

prepare_runtime() {
  local node_version="${GITNEXUS_NODE_VERSION:-$NODE_VERSION_DEFAULT}"
  local node_bin_root="${GITNEXUS_NODE_BIN_ROOT:-$HOME/.nvm/versions/node/${node_version}/bin}"
  local sdk_path

  [ -x "${node_bin_root}/node" ] || die "missing node binary at ${node_bin_root}/node"
  [ -x "${node_bin_root}/npm" ] || die "missing npm binary at ${node_bin_root}/npm"

  sdk_path="$(xcrun --show-sdk-path)"
  export PATH="${node_bin_root}:$PATH"
  hash -r

  export GITNEXUS_VERSION="${GITNEXUS_VERSION:-$GITNEXUS_VERSION_DEFAULT}"
  export GITNEXUS_INSTALL_ROOT="${GITNEXUS_INSTALL_ROOT:-$HOME/.cache/gitnexus-cli/${GITNEXUS_VERSION}}"
  export GITNEXUS_NPM_CACHE="${GITNEXUS_NPM_CACHE:-$HOME/.cache/gitnexus-npm}"
  export GITNEXUS_CPLUS_INCLUDE_PATH="${GITNEXUS_CPLUS_INCLUDE_PATH:-${sdk_path}/usr/include/c++/v1}"
  export CPLUS_INCLUDE_PATH="$GITNEXUS_CPLUS_INCLUDE_PATH"
  export GITNEXUS_BIN="${GITNEXUS_INSTALL_ROOT}/node_modules/.bin/gitnexus"

  mkdir -p "$GITNEXUS_INSTALL_ROOT" "$GITNEXUS_NPM_CACHE"
}

bootstrap_install() {
  prepare_runtime

  if [ -x "$GITNEXUS_BIN" ]; then
    log "gitnexus already installed at $GITNEXUS_BIN"
    "$GITNEXUS_BIN" --version
    return 0
  fi

  log "installing gitnexus@$GITNEXUS_VERSION into $GITNEXUS_INSTALL_ROOT"
  cat > "${GITNEXUS_INSTALL_ROOT}/package.json" <<'EOF'
{
  "name": "gitnexus-cli-cache",
  "private": true
}
EOF

  (
    cd "$GITNEXUS_INSTALL_ROOT" &&
    npm install --no-fund --no-audit "gitnexus@${GITNEXUS_VERSION}"
  )

  [ -x "$GITNEXUS_BIN" ] || die "gitnexus install finished without binary"
  "$GITNEXUS_BIN" --version
}

snapshot_side_effects() {
  local repo_root="$1"
  local snapshot_dir

  snapshot_dir="$(mktemp -d "${TMPDIR:-/tmp}/gitnexus-side-effects.XXXXXX")"

  if [ -f "${repo_root}/AGENTS.md" ]; then
    cp "${repo_root}/AGENTS.md" "${snapshot_dir}/AGENTS.md"
  fi
  if [ -f "${repo_root}/CLAUDE.md" ]; then
    cp "${repo_root}/CLAUDE.md" "${snapshot_dir}/CLAUDE.md"
  fi
  if [ -f "${repo_root}/.gitignore" ]; then
    cp "${repo_root}/.gitignore" "${snapshot_dir}/.gitignore"
  fi
  if [ -d "${repo_root}/.claude/skills/gitnexus" ]; then
    mkdir -p "${snapshot_dir}/.claude/skills"
    cp -R "${repo_root}/.claude/skills/gitnexus" "${snapshot_dir}/.claude/skills/gitnexus"
  fi

  printf '%s\n' "$snapshot_dir"
}

restore_side_effects() {
  local repo_root="$1"
  local snapshot_dir="$2"

  if [ -f "${snapshot_dir}/AGENTS.md" ]; then
    cp "${snapshot_dir}/AGENTS.md" "${repo_root}/AGENTS.md"
  else
    rm -f "${repo_root}/AGENTS.md"
  fi

  if [ -f "${snapshot_dir}/CLAUDE.md" ]; then
    cp "${snapshot_dir}/CLAUDE.md" "${repo_root}/CLAUDE.md"
  else
    rm -f "${repo_root}/CLAUDE.md"
  fi

  if [ -f "${snapshot_dir}/.gitignore" ]; then
    cp "${snapshot_dir}/.gitignore" "${repo_root}/.gitignore"
  fi

  if [ -d "${snapshot_dir}/.claude/skills/gitnexus" ]; then
    mkdir -p "${repo_root}/.claude/skills"
    rm -rf "${repo_root}/.claude/skills/gitnexus"
    cp -R "${snapshot_dir}/.claude/skills/gitnexus" "${repo_root}/.claude/skills/gitnexus"
  else
    rm -rf "${repo_root}/.claude/skills/gitnexus"
  fi
}

verify_index_artifacts() {
  local repo_root="$1"
  local meta_path="${repo_root}/.gitnexus/meta.json"
  local registry_path="$HOME/.gitnexus/registry.json"

  [ -f "$meta_path" ] || die "missing GitNexus meta at $meta_path"
  [ -f "$registry_path" ] || die "missing GitNexus registry at $registry_path"

  python3 - <<'PY' "$meta_path" "$registry_path" "$repo_root"
import json
import sys
from pathlib import Path

meta_path = Path(sys.argv[1])
registry_path = Path(sys.argv[2])
repo_root = str(Path(sys.argv[3]).resolve())

meta = json.loads(meta_path.read_text())
registry = json.loads(registry_path.read_text())
if meta.get("repoPath") != repo_root:
    raise SystemExit(f"meta repoPath mismatch: {meta.get('repoPath')} != {repo_root}")
if not any(str(Path(entry.get("path", "")).resolve()) == repo_root for entry in registry):
    raise SystemExit(f"registry missing repo: {repo_root}")
print("INDEX_VERIFY_OK", meta.get("stats", {}))
PY
}

run_gitnexus() {
  bootstrap_install >/dev/null
  "$GITNEXUS_BIN" "$@"
}

cmd_bootstrap() {
  bootstrap_install
}

cmd_status() {
  local repo_root
  repo_root="$(resolve_repo_root "${1:-$PWD}")"
  (
    cd "$repo_root" &&
    run_gitnexus status
  )
}

cmd_list() {
  run_gitnexus list
}

cmd_clean() {
  local repo_root
  repo_root="$(resolve_repo_root "${1:-$PWD}")"
  shift || true
  (
    cd "$repo_root" &&
    run_gitnexus clean "$@"
  )
}

cmd_passthrough() {
  local subcommand="$1"
  shift || true
  run_gitnexus "$subcommand" "$@"
}

cmd_analyze() {
  local repo_root
  local snapshot_dir
  repo_root="$(resolve_repo_root "${1:-$PWD}")"
  shift || true
  snapshot_dir="$(snapshot_side_effects "$repo_root")"
  _gitnexus_cleanup_repo_root="$repo_root"
  _gitnexus_cleanup_snapshot_dir="$snapshot_dir"
  trap cleanup_side_effects EXIT

  (
    cd "$repo_root" &&
    run_gitnexus analyze "$repo_root" "$@"
  )

  verify_index_artifacts "$repo_root"
  cleanup_side_effects
  trap - EXIT
  _gitnexus_cleanup_repo_root=""
  _gitnexus_cleanup_snapshot_dir=""
}

main() {
  local command="${1:-}"
  if [ -z "$command" ]; then
    usage
    exit 1
  fi
  shift || true

  case "$command" in
    bootstrap)
      cmd_bootstrap "$@"
      ;;
    status)
      cmd_status "$@"
      ;;
    analyze)
      cmd_analyze "$@"
      ;;
    list)
      cmd_list "$@"
      ;;
    clean)
      cmd_clean "$@"
      ;;
    query|context|impact)
      cmd_passthrough "$command" "$@"
      ;;
    -h|--help|help)
      usage
      ;;
    *)
      die "unknown command: $command"
      ;;
  esac
}

main "$@"
