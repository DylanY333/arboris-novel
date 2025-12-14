#!/usr/bin/env bash
set -euo pipefail

MEM_REPO="/Users/dylanyeh/Dev/Projects/novel-system-memory"
if [[ ! -d "$MEM_REPO" ]]; then
  echo "Memory repo not found: $MEM_REPO"
  exit 2
fi

cd "$MEM_REPO"
./scripts/query_memory.sh "${@:-latest}"
