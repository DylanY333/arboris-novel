#!/usr/bin/env bash
set -euo pipefail

repo_root="UNKNOWN"
git_remote="NONE"
git_branch="UNKNOWN"
workspace_clean="0"

if command -v git >/dev/null 2>&1; then
  if repo_root="$(git rev-parse --show-toplevel 2>/dev/null)"; then
    :
  else
    repo_root="UNKNOWN"
  fi

  if git_remote="$(git remote get-url bshare 2>/dev/null)"; then
    :
  else
    git_remote="NONE"
  fi

  if git_branch="$(git rev-parse --abbrev-ref HEAD 2>/dev/null)"; then
    if [ "${git_branch}" = "HEAD" ]; then
      git_branch="DETACHED"
    fi
  else
    git_branch="UNKNOWN"
  fi

  if git status --porcelain >/dev/null 2>&1; then
    if [ -z "$(git status --porcelain 2>/dev/null)" ]; then
      workspace_clean="1"
    else
      workspace_clean="0"
    fi
  else
    workspace_clean="0"
  fi
fi

echo "MSWEA_REPO_ROOT=${repo_root}"
echo "MSWEA_GIT_REMOTE=${git_remote}"
echo "MSWEA_GIT_BRANCH=${git_branch}"
echo "MSWEA_WORKSPACE_CLEAN=${workspace_clean}"
