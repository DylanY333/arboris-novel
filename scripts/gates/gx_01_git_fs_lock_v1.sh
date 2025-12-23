#!/usr/bin/env bash
set -euo pipefail
source scripts/gates/_gx_lib_v1.sh
must_on_main_and_clean

ROOT="$(repo_root)"
cd "$ROOT"

# Try creating a temp lock-like file inside .git
tmp=".git/_gx_perm_test.$$"
set +e
( umask 077 && : > "$tmp" ) 2>/dev/null
rc=$?
set -e

if [[ $rc -ne 0 ]]; then
  emit4 "GX-01" "Human(Environment)" "Fix .git permissions/locks (chmod/chown/xattr/chflags); retry git operations" "EnvFix"
  exit 1
fi
rm -f "$tmp" >/dev/null 2>&1 || true
echo "OK: .git writable test passed"
exit 0
