#!/usr/bin/env bash
set -euo pipefail

root_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
policy_path="docs/mswea/contracts/taskcard_renderer_generation_policy_v2.md"
research_path="docs/mswea/research/P0-RENDER-002.github_search.md"

full_policy="$root_dir/$policy_path"
full_research="$root_dir/$research_path"

if [[ ! -f "$full_policy" ]]; then
  echo "Missing policy file: $policy_path" >&2
  exit 1
fi

if [[ ! -f "$full_research" ]]; then
  echo "Missing research file: $research_path" >&2
  exit 1
fi

if ! git -C "$root_dir" ls-files --error-unmatch "$policy_path" >/dev/null 2>&1; then
  echo "Policy file not tracked: $policy_path" >&2
  exit 1
fi

if ! git -C "$root_dir" ls-files --error-unmatch "$research_path" >/dev/null 2>&1; then
  echo "Research file not tracked: $research_path" >&2
  exit 1
fi

required_tokens=(
  "PM_BACKLOG_SIGNAL_BLOCK"
  "./scripts/guards/mswea_taskmap_reconciliation_v1_run_all.sh"
  "docs/mswea/evidence/taskmap_reconciliation_v1.json"
  "AUTHORITATIVE_SOURCE"
  "BACKLOG_TOTAL"
  "BACKLOG_BY_TRACK"
  "REASON=TASKMAP_SCHEMA_MISMATCH"
  "DETERMINISTIC_OUTPUT"
)

for token in "${required_tokens[@]}"; do
  if ! grep -Fq "$token" "$full_policy"; then
    echo "Missing token in policy: $token" >&2
    exit 1
  fi
done

queries_line=$(grep -n '^## Queries' "$full_research" | awk -F: 'NR==1{print $1}')
repos_line=$(grep -n '^## Repos' "$full_research" | awk -F: 'NR==1{print $1}')

if [[ -z "$queries_line" || -z "$repos_line" ]]; then
  echo "Missing required sections in $research_path" >&2
  exit 1
fi

if [[ "$queries_line" -ge "$repos_line" ]]; then
  echo "Section order invalid in $research_path" >&2
  exit 1
fi

query_count=$(awk '
  BEGIN {in_section=0; count=0}
  /^## Queries$/ {in_section=1; next}
  /^## / {if (in_section==1) in_section=0}
  {if (in_section==1 && $0 ~ /^[-*] /) count++}
  END {print count}
' "$full_research")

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
' "$full_research")

if [[ "$repo_count" -lt 3 ]]; then
  echo "Repos section needs at least 3 repos" >&2
  exit 1
fi

if [[ "$repo_missing" -ne 0 ]]; then
  echo "Each repo must include Repo, Key files, and Adopted entries" >&2
  exit 1
fi

if ! grep -Fqi "status block" "$full_research"; then
  echo "Research Adopted mapping missing status block" >&2
  exit 1
fi

if ! grep -Fqi "link block" "$full_research"; then
  echo "Research Adopted mapping missing link block" >&2
  exit 1
fi

if ! grep -Fqi "PM readable block" "$full_research"; then
  echo "Research Adopted mapping missing PM readable block" >&2
  exit 1
fi

echo "mswea_taskcard_generation_policy_v2: OK"
