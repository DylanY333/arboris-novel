#!/bin/sh
set -eu

GUARD_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
HARNESS_DIR=$(CDPATH= cd -- "$GUARD_DIR/.." && pwd)
ROOT_DIR=$(CDPATH= cd -- "$HARNESS_DIR/.." && pwd)

"$HARNESS_DIR/qa/run_dry_tests.sh"

RUNS_DIR="$ROOT_DIR/.mswea/qa_runs"
LATEST_RUN=$(ls -1 "$RUNS_DIR" 2>/dev/null | tail -n 1 || true)
if [ -z "$LATEST_RUN" ]; then
  echo "No run directory created under $RUNS_DIR" >&2
  exit 1
fi

SUMMARY_JSON="$RUNS_DIR/$LATEST_RUN/summary.json"
SUMMARY_MD="$RUNS_DIR/$LATEST_RUN/summary.md"

if [ ! -s "$SUMMARY_JSON" ]; then
  echo "Missing or empty summary.json: $SUMMARY_JSON" >&2
  exit 1
fi

if [ ! -s "$SUMMARY_MD" ]; then
  echo "Missing or empty summary.md: $SUMMARY_MD" >&2
  exit 1
fi

echo "PASS"
