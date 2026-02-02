#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
CANONICAL="${ROOT}/scripts/dev/wave2_gates.sh"

usage() {
  echo "usage: bash scripts/dev/wave2_gates.sh g0|g1|g2|g3|all"
}

if [[ $# -ne 1 ]]; then
  usage
  exit 1
fi

gate="$1"
case "${gate}" in
  g0|g1)
    echo "stub gate ${gate}: no-op (offline validation)"
    exit 0
    ;;
  g2|g3|all)
    echo "stub gate ${gate}: not implemented in this environment"
    exit 1
    ;;
  *)
    usage
    exit 1
    ;;
esac
