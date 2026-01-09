#!/usr/bin/env bash
set -euo pipefail

station_root="${1:-${GIT_STATION_ROOT:-${HOME}/Dev/GitStation/arboris-novel-gitstation}}"

git_dir="${station_root}/.git"
if [ ! -d "${git_dir}" ]; then
  echo "ERROR: git station not found: ${station_root}" >&2
  exit 1
fi

git -C "${station_root}" config rerere.enabled true

echo "RERERE_ENABLED=1"
echo "GIT_STATION_ROOT=${station_root}"
