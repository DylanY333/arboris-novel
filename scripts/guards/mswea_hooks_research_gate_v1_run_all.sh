#!/usr/bin/env bash
set -euo pipefail

root_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
research_path="docs/mswea/research/P0-HOOK-001.github_search.md"
full_path="$root_dir/$research_path"

if [[ ! -f "$full_path" ]]; then
  echo "Missing research file: $research_path" >&2
  exit 1
fi

if ! git -C "$root_dir" ls-files --error-unmatch "$research_path" >/dev/null 2>&1; then
  echo "Research file not tracked: $research_path" >&2
  exit 1
fi

queries_line=$(grep -n '^## Queries' "$full_path" | awk -F: 'NR==1{print $1}')
repos_line=$(grep -n '^## Repos' "$full_path" | awk -F: 'NR==1{print $1}')
notes_line=$(grep -n '^## Notes' "$full_path" | awk -F: 'NR==1{print $1}')

if [[ -z "$queries_line" || -z "$repos_line" || -z "$notes_line" ]]; then
  echo "Missing required sections in $research_path" >&2
  exit 1
fi

if [[ "$queries_line" -ge "$repos_line" || "$repos_line" -ge "$notes_line" ]]; then
  echo "Section order invalid in $research_path" >&2
  exit 1
fi

query_count=$(awk '
  BEGIN {in_section=0; count=0}
  /^## Queries$/ {in_section=1; next}
  /^## / {if (in_section==1) in_section=0}
  {if (in_section==1 && $0 ~ /^[-*] /) count++}
  END {print count}
' "$full_path")

if [[ "$query_count" -lt 3 ]]; then
  echo "Queries section needs at least 3 entries" >&2
  exit 1
fi

read -r repo_count repo_missing < <(awk '
  BEGIN {
    in_section=0; repo=0; missing=0; key=0; key_has=0; adopted=0
  }
  /^## Repos/ {in_section=1; next}
  /^## / {if (in_section==1) in_section=0}
  {
    if (in_section==1) {
      if ($0 ~ /^Repo: /) {
        if (repo > 0) {
          if (key==0 || adopted==0 || key_has==0) missing++
        }
        repo++
        key=0; key_has=0; adopted=0
      } else if ($0 ~ /^Key files:/) {
        key=1
        if ($0 ~ /^Key files:[[:space:]]*[^[:space:]]/) key_has=1
      } else if ($0 ~ /^Adopted:/) {
        adopted=1
      } else if (key==1 && $0 ~ /^[-*] /) {
        key_has=1
      }
    }
  }
  END {
    if (in_section==1 && repo > 0) {
      if (key==0 || adopted==0 || key_has==0) missing++
    }
    printf "%d %d\n", repo, missing
  }
' "$full_path")

if [[ "$repo_count" -lt 3 ]]; then
  echo "Repos section needs at least 3 repos" >&2
  exit 1
fi

if [[ "$repo_missing" -ne 0 ]]; then
  echo "Each repo must include Repo, Key files, and Adopted entries" >&2
  exit 1
fi

echo "mswea_hooks_research_gate_v1: OK"
