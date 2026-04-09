#!/usr/bin/env bash
set -euo pipefail

_default_project_root="${HOME}/Dev/Projects/arboris-novel-v1.1.0-enhanced"
_default_mswea_factory_root="${HOME}/Dev/MSWEA-Factory"
_default_git_station_root="${HOME}/Dev/GitStation/arboris-novel-gitstation"

if [[ -z "${PROJECT_ROOT:-}" ]]; then
  PROJECT_ROOT="${_default_project_root}"
  echo "ROOT_FALLBACK_USED=PROJECT_ROOT"
fi

if [[ -z "${MSWEA_FACTORY_ROOT:-}" ]]; then
  MSWEA_FACTORY_ROOT="${_default_mswea_factory_root}"
  echo "ROOT_FALLBACK_USED=MSWEA_FACTORY_ROOT"
fi

if [[ -z "${GIT_STATION_ROOT:-}" ]]; then
  GIT_STATION_ROOT="${_default_git_station_root}"
  echo "ROOT_FALLBACK_USED=GIT_STATION_ROOT"
fi

echo "PROJECT_ROOT=${PROJECT_ROOT}"
echo "MSWEA_FACTORY_ROOT=${MSWEA_FACTORY_ROOT}"
echo "GIT_STATION_ROOT=${GIT_STATION_ROOT}"

export PROJECT_ROOT
export MSWEA_FACTORY_ROOT
export GIT_STATION_ROOT
