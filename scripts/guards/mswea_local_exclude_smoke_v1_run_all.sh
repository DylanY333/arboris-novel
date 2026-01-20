#!/usr/bin/env bash
set -euo pipefail

pattern=".local_tools/"

echo "EVD-0 workspace porcelain"
porcelain=$(git status --porcelain)
if [ -n "$porcelain" ]; then
  echo "$porcelain"
else
  echo "(clean)"
fi

echo "EVD-1 exclude status"
exclude_path=".git/info/exclude"
exclude_enabled="no"
if [ -f "$exclude_path" ]; then
  if awk '{gsub(/^[[:space:]]+|[[:space:]]+$/, ""); print}' "$exclude_path" | grep -Fxq "$pattern"; then
    exclude_enabled="yes"
  fi
fi

echo "pattern=$pattern"
echo "exclude_enabled=$exclude_enabled"

echo "EVD-2 decision"
local_untracked="no"
if git status --porcelain | awk '{print $1 " " $2}' | grep -q "^\?\?"; then
  if git status --porcelain | grep -Eq "^\?\? \\.local_tools/?$"; then
    local_untracked="yes"
  fi
fi

echo "localtools_untracked=$local_untracked"

if [ "$local_untracked" = "yes" ] && [ "$exclude_enabled" = "yes" ]; then
  echo "decision=PASS"
  echo "reason=LOCAL_EXCLUDE_ENABLED"
  exit 0
fi

if [ "$local_untracked" = "yes" ] && [ "$exclude_enabled" = "no" ]; then
  echo "decision=FAIL"
  echo "reason=LOCALTOOLS_UNTRACKED_BLOCKING"
  exit 1
fi

echo "decision=PASS"
echo "reason=LOCALTOOLS_NOT_UNTRACKED"
exit 0
