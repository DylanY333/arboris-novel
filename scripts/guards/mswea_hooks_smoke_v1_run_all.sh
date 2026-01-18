#!/usr/bin/env bash
set -euo pipefail

root_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

require_file() {
  local rel="$1"
  if [[ ! -f "$root_dir/$rel" ]]; then
    echo "Missing required file: $rel" >&2
    exit 1
  fi
}

require_file "scripts/tools/mswea_factory_hooks_install_v1.py"
require_file "scripts/tools/mswea_factory_hooks_templates_v1/pre-commit"
require_file "scripts/tools/mswea_factory_hooks_templates_v1/pre-push"
require_file "scripts/guards/mswea_factory_preflight_gate_v1_run_all.sh"

research_path="docs/mswea/research/P0-HOOK-001.github_search.md"
research_tracked=0
if git -C "$root_dir" ls-files --error-unmatch "$research_path" >/dev/null 2>&1; then
  research_tracked=1
fi

echo "RESEARCH_REQUIRED=1"
echo "RESEARCH_TRACKED=$research_tracked"
if [[ "$research_tracked" -eq 0 || ! -f "$root_dir/$research_path" ]]; then
  echo "RESEARCH_MISSING=1"
  echo "Research missing or untracked: $research_path"
  exit 1
fi

scratch_dir="$(mktemp -d)"
cleanup() {
  rm -rf "$scratch_dir"
}
trap cleanup EXIT

git -C "$scratch_dir" init -q

python3 "$root_dir/scripts/tools/mswea_factory_hooks_install_v1.py" --repo-root "$scratch_dir"

pre_commit_hook="$scratch_dir/.git/hooks/pre-commit"
pre_push_hook="$scratch_dir/.git/hooks/pre-push"

if [[ ! -f "$pre_commit_hook" ]]; then
  echo "pre-commit hook missing" >&2
  exit 1
fi
if [[ ! -f "$pre_push_hook" ]]; then
  echo "pre-push hook missing" >&2
  exit 1
fi
if [[ ! -x "$pre_commit_hook" ]]; then
  echo "pre-commit hook not executable" >&2
  exit 1
fi
if [[ ! -x "$pre_push_hook" ]]; then
  echo "pre-push hook not executable" >&2
  exit 1
fi

if ! cmp -s "$root_dir/scripts/tools/mswea_factory_hooks_templates_v1/pre-commit" "$pre_commit_hook"; then
  echo "pre-commit hook content mismatch" >&2
  exit 1
fi
if ! cmp -s "$root_dir/scripts/tools/mswea_factory_hooks_templates_v1/pre-push" "$pre_push_hook"; then
  echo "pre-push hook content mismatch" >&2
  exit 1
fi

pre_commit_sum_before="$(shasum -a 256 "$pre_commit_hook" | awk '{print $1}')"
pre_push_sum_before="$(shasum -a 256 "$pre_push_hook" | awk '{print $1}')"

python3 "$root_dir/scripts/tools/mswea_factory_hooks_install_v1.py" --repo-root "$scratch_dir"

pre_commit_sum_after="$(shasum -a 256 "$pre_commit_hook" | awk '{print $1}')"
pre_push_sum_after="$(shasum -a 256 "$pre_push_hook" | awk '{print $1}')"

if [[ "$pre_commit_sum_before" != "$pre_commit_sum_after" ]]; then
  echo "pre-commit hook not idempotent" >&2
  exit 1
fi
if [[ "$pre_push_sum_before" != "$pre_push_sum_after" ]]; then
  echo "pre-push hook not idempotent" >&2
  exit 1
fi

echo "mswea_hooks_smoke_v1: OK"
