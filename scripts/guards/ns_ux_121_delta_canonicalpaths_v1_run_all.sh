#!/usr/bin/env bash
set -euo pipefail
echo "=== NS-UX-121-Delta-CanonicalPaths-v1 | RUN_ALL ==="
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"
echo "root=$ROOT"
echo
echo "=== workspace status (porcelain) ==="
git status --porcelain
echo
echo "=== scope guard (ONLY 2 files) ==="
ALLOWED=(
"docs/module_maps/module12_writingdesk_consume_snapshot_paths_v1.md"
"scripts/guards/ns_ux_121_delta_canonicalpaths_v1_run_all.sh"
)
changed="$(git status --porcelain | awk '{print $2}' | sort -u)"
bad=()
while IFS= read -r f; do
  [[ -z "$f" ]] && continue
  ok=0
  for a in "${ALLOWED[@]}"; do [[ "$f" == "$a" ]] && ok=1 && break; done
  [[ $ok -eq 0 ]] && bad+=("$f")
done <<< "$changed"
if [[ ${#bad[@]} -ne 0 ]]; then
  echo "FAIL: out-of-scope:"
  printf " - %s\n" "${bad[@]}"
  exit 1
fi
echo "OK: scope clean"
echo
echo "=== required tokens (rg hits) ==="
rg -n "CANONICAL_SNAPSHOT_SOURCE|CANONICAL_READ_ENTRYPOINT|RED LINES" docs/module_maps/module12_writingdesk_consume_snapshot_paths_v1.md >/dev/null
rg -n "snapshot_source:|read_entrypoint:" docs/module_maps/module12_writingdesk_consume_snapshot_paths_v1.md >/dev/null
echo "OK: required tokens present"
echo
echo "PASS"
exit 0
