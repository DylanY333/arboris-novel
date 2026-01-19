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

require_file "scripts/ci/mswea_factory_ci_gate_v1.sh"
require_file "scripts/tools/mswea_factory_server_hook_install_v1.py"

echo "EVD-0=execbit-tree-invalid-list"
print_limit=20
echo "EXECBIT_TREE_INVALID_PRINT_LIMIT=${print_limit}"
invalid_paths=()
while IFS= read -r path; do
  [ -z "$path" ] && continue
  invalid_paths+=("$path")
done < <(git -C "$root_dir" ls-files -s -- scripts/guards/*.sh | awk '$1=="100644"{print $4}')
invalid_count="${#invalid_paths[@]}"
echo "EXECBIT_TREE_INVALID_COUNT=${invalid_count}"
if [ "${invalid_count}" -gt 0 ]; then
  printed=0
  for path in "${invalid_paths[@]}"; do
    if [ "${printed}" -ge "${print_limit}" ]; then
      break
    fi
    echo "EXECBIT_TREE_INVALID path=${path}"
    printed=$((printed + 1))
  done
fi

tmp_root="$(mktemp -d)"
cleanup() {
  rm -rf "$tmp_root"
}
trap cleanup EXIT

bare_dir="$tmp_root/bare.git"
work_dir="$tmp_root/work"

git init --bare "$bare_dir" >/dev/null
python3 "$root_dir/scripts/tools/mswea_factory_server_hook_install_v1.py" \
  --bare-git-dir "$bare_dir"

mkdir -p "$work_dir"
git -C "$root_dir" checkout-index -a -f --prefix="$work_dir/"
git -C "$work_dir" init -q
git -C "$work_dir" add -A
git -C "$work_dir" \
  -c user.name="mswea-smoke" \
  -c user.email="mswea-smoke@example.local" \
  commit -q -m "mswea server ci gate smoke"

branch_name="$(git -C "$work_dir" rev-parse --abbrev-ref HEAD)"
git -C "$work_dir" remote add origin "$bare_dir"
set +e
push_output="$(git -C "$work_dir" push origin "HEAD:refs/heads/${branch_name}" 2>&1)"
push_status=$?
set -e
printf "%s\n" "$push_output"
if echo "$push_output" | grep -q 'GATE_RESULT=PASS' && echo "$push_output" | grep -q 'GATE_RESULT=FAIL'; then
  echo "REASON=GATE_RESULT_CONFLICT"
  exit 1
fi
if echo "$push_output" | grep -q 'REASON=EXECBIT_TREE_INVALID'; then
  exit 1
fi
if echo "$push_output" | grep -q 'GATE_RESULT=FAIL'; then
  exit 1
fi
if [ "$push_status" -ne 0 ]; then
  exit "$push_status"
fi

echo "mswea_factory_server_ci_gate_smoke_v1: OK"
