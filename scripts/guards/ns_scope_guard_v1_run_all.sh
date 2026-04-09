#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"

echo "=== NS-SCOPE-GUARD-v1 | RUN_ALL ==="
echo "root=$ROOT"

source "$ROOT/scripts/tools/ns_scope_filter_v1.sh"

TMP="$(mktemp)"
trap 'rm -f "$TMP"' EXIT

find "$ROOT/scripts/tools" "$ROOT/scripts/guards" "$ROOT/docs/mswea/contracts" -type f > "$TMP"

filter_in_scope < "$TMP" | fail_if_excluded_present

echo "PASS"
