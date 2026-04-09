#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage:
  gitnexus_runtime_mirror_index_v1.sh [--profile runtime-core|runtime-with-tools] [source_repo]

Build a curated runtime-only mirror, then index it through
scripts/tools/gitnexus_enablement_entry_v1.sh.
EOF
}

log() {
  printf '[gitnexus-mirror] %s\n' "$*"
}

die() {
  printf '[gitnexus-mirror] ERROR: %s\n' "$*" >&2
  exit 1
}

resolve_source_repo() {
  local candidate="${1:-$PWD}"
  (
    cd "$candidate" &&
    git rev-parse --show-toplevel
  )
}

_gitnexus_mirror_include_file=""

cleanup_include_file() {
  if [ -n "${_gitnexus_mirror_include_file}" ] && [ -f "${_gitnexus_mirror_include_file}" ]; then
    rm -f "${_gitnexus_mirror_include_file}"
  fi
}

build_include_file() {
  local profile="$1"
  local include_file="$2"

  cat > "$include_file" <<'EOF'
+ /
+ /backend/
+ /backend/app/***
+ /backend/prompts/***
+ /frontend/
+ /frontend/src/***
+ /task_registry/***
+ /package.json
+ /frontend/package.json
+ /frontend/tsconfig.json
+ /frontend/vite.config.*
+ /pyproject.toml
+ /requirements*.txt
EOF

  case "$profile" in
    runtime-core)
      ;;
    runtime-with-tools)
      cat >> "$include_file" <<'EOF'
+ /scripts/***
EOF
      ;;
    *)
      die "unsupported profile: ${profile}"
      ;;
  esac

  cat >> "$include_file" <<'EOF'
- *
EOF
}

main() {
  local profile="runtime-core"
  local source_repo=""
  local source_root
  local wrapper
  local mirror_root
  local source_commit
  local repo_name
  local repo_mirror_name
  local include_file
  local metadata_path
  local query_probe

  while [ "$#" -gt 0 ]; do
    case "$1" in
      --help|-h)
        usage
        exit 0
        ;;
      --profile)
        [ "$#" -ge 2 ] || die "--profile requires a value"
        profile="$2"
        shift 2
        ;;
      *)
        if [ -n "$source_repo" ]; then
          die "unexpected extra argument: $1"
        fi
        source_repo="$1"
        shift
        ;;
    esac
  done

  source_root="$(resolve_source_repo "${source_repo:-$PWD}")"
  wrapper="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/gitnexus_enablement_entry_v1.sh"
  [ -x "$wrapper" ] || die "missing wrapper at $wrapper"

  repo_name="$(basename "$source_root")"
  repo_mirror_name="${repo_name}-${profile}-mirror"
  mirror_root="${GITNEXUS_RUNTIME_MIRROR_ROOT:-$HOME/.cache/gitnexus-mirrors/${repo_mirror_name}}"
  metadata_path="${mirror_root}/.gitnexus-runtime-mirror-source.json"
  query_probe="${GITNEXUS_RUNTIME_MIRROR_QUERY:-story engine}"

  source_commit="$(git -C "$source_root" rev-parse HEAD)"
  include_file="$(mktemp "${TMPDIR:-/tmp}/gitnexus-mirror-includes.XXXXXX")"
  _gitnexus_mirror_include_file="$include_file"
  trap cleanup_include_file EXIT

  build_include_file "$profile" "$include_file"

  mkdir -p "$mirror_root"

  if [ ! -d "${mirror_root}/.git" ]; then
    log "initializing mirror git repo at ${mirror_root}"
    git init -q "$mirror_root"
  fi

  log "syncing ${profile} mirror from ${source_root}"
  find "$mirror_root" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +
  rsync -a --delete --prune-empty-dirs --filter="merge ${include_file}" "${source_root}/" "${mirror_root}/"

  cat > "$metadata_path" <<EOF
{
  "schema": "gitnexus_runtime_mirror_source_v1",
  "generated_at_utc": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "source_repo": "${source_root}",
  "source_commit": "${source_commit}",
  "mirror_repo": "${mirror_root}",
  "mirror_repo_name": "${repo_mirror_name}",
  "profile": "${profile}",
  "curation_policy": {
    "include_backend_app": true,
    "include_backend_prompts": true,
    "include_frontend_src": true,
    "include_scripts": $( [ "$profile" = "runtime-with-tools" ] && printf true || printf false ),
    "include_task_registry": true,
    "exclude_artifacts": true,
    "exclude_tests": true,
    "exclude_generated_evidence": true,
    "exclude_docs": true
  }
}
EOF

  git -C "$mirror_root" add -A
  if ! git -C "$mirror_root" diff --cached --quiet; then
    git -C "$mirror_root" -c user.name='GitNexus Mirror' -c user.email='gitnexus-mirror@local' commit -qm "runtime mirror sync ${source_commit}"
  fi

  log "indexing curated runtime mirror"
  /bin/bash "$wrapper" analyze "$mirror_root"
  /bin/bash "$wrapper" status "$mirror_root"

  log "query probe on mirror repo name ${repo_mirror_name}"
  "${GITNEXUS_INSTALL_ROOT:-$HOME/.cache/gitnexus-cli/1.4.1}/node_modules/.bin/gitnexus" \
    query "$query_probe" --repo "$repo_mirror_name" --limit 3

  cleanup_include_file
  trap - EXIT
  _gitnexus_mirror_include_file=""
}

main "$@"
