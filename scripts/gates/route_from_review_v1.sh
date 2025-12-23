#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

# Wrapper for review verdict routing. Always exits 0.
# usage:
#   cat review.txt | bash scripts/gates/route_from_review_v1.sh
#   bash scripts/gates/route_from_review_v1.sh review.txt

INPUT_FILE="${1:-}"

if [[ -n "$INPUT_FILE" ]]; then
  if [[ ! -f "$INPUT_FILE" ]]; then
    echo "gate=UNCLASSIFIED"
    echo "owner=Human+Architect"
    echo "next=Input file missing; provide the review text file"
    echo "task_type=Unknown"
    exit 0
  fi
  TEXT="$(cat "$INPUT_FILE")"
else
  TEXT="$(cat)"
fi

# If empty input, return UNCLASSIFIED (do not guess)
if [[ -z "${TEXT//[[:space:]]/}" ]]; then
  echo "gate=UNCLASSIFIED"
  echo "owner=Human+Architect"
  echo "next=No review text provided; paste full reviewer verdict or guard stdout"
  echo "task_type=Unknown"
  exit 0
fi

ROUTER="scripts/gates/route_on_failure_v1.sh"
if [[ ! -f "$ROUTER" ]]; then
  echo "gate=UNCLASSIFIED"
  echo "owner=Human+Architect"
  echo "next=Missing router script: $ROUTER"
  echo "task_type=ToolingFix"
  exit 0
fi

set +e
ROUTE_OUT="$(printf "%s" "$TEXT" | bash "$ROUTER" --from-stdin)"
RC=$?
set -e

if [[ $RC -ne 0 || -z "${ROUTE_OUT//[[:space:]]/}" ]]; then
  echo "gate=UNCLASSIFIED"
  echo "owner=Human+Architect"
  echo "next=Router failed or returned empty output"
  echo "task_type=ToolingFix"
  exit 0
fi

echo "$ROUTE_OUT"
exit 0
