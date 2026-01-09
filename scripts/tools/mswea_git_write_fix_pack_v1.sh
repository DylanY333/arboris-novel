#!/usr/bin/env bash
set -euo pipefail

APPLY_FIX="${MSWEA_FIX_APPLY:-0}"

echo "FIX_PACK=mswea_git_write_fix_pack_v1"

echo "CMD=ls -la .git/index.lock"
echo "ls -la .git/index.lock"
echo "CMD=ls -ld .git"
echo "ls -ld .git"
echo "CMD=ls -lO .git"
echo "ls -lO .git"

echo "CMD=rm -f .git/index.lock"
if [[ "${APPLY_FIX}" == "1" ]]; then
  rm -f .git/index.lock
else
  echo "rm -f .git/index.lock"
fi

echo "CMD=rm -f .git/ORIG_HEAD.lock"
if [[ "${APPLY_FIX}" == "1" ]]; then
  rm -f .git/ORIG_HEAD.lock
else
  echo "rm -f .git/ORIG_HEAD.lock"
fi

echo "CMD=sudo chown -R \"$(whoami)\":staff .git"
echo "sudo chown -R \"$(whoami)\":staff .git"
echo "CMD=sudo chmod -R u+rwX .git"
echo "sudo chmod -R u+rwX .git"
echo "CMD=sudo chflags -R nouchg,noschg ."
echo "sudo chflags -R nouchg,noschg ."

echo "CMD=touch .git/index.lock && rm .git/index.lock"
echo "touch .git/index.lock && rm .git/index.lock"
echo "CMD=touch .git/ORIG_HEAD.lock && rm .git/ORIG_HEAD.lock"
echo "touch .git/ORIG_HEAD.lock && rm .git/ORIG_HEAD.lock"
echo "CMD=git add -n ."
echo "git add -n ."
echo "CMD=git commit --dry-run"
echo "git commit --dry-run"
