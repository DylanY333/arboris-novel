#!/bin/sh
set -eu

GUARD_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
HARNESS_DIR=$(CDPATH= cd -- "$GUARD_DIR/.." && pwd)
ROOT_DIR=$(CDPATH= cd -- "$HARNESS_DIR/.." && pwd)

RUN_LIVE="$HARNESS_DIR/live/run_live_scenario.sh"
SCENARIO_DIR="$HARNESS_DIR/live/scenarios"

if [ ! -x "$RUN_LIVE" ]; then
  echo "Missing runner: $RUN_LIVE" >&2
  exit 2
fi

RETRY_RUN_DIR=$($RUN_LIVE "$SCENARIO_DIR/LIVE-RETRY-001.yaml")
SEM_RUN_DIR=$($RUN_LIVE "$SCENARIO_DIR/LIVE-SEM-001.yaml")

check_evidence() {
  run_dir="$1"
  for file in stdout.txt exitcode traj.json meta.json; do
    if [ ! -s "$run_dir/$file" ]; then
      echo "Missing or empty $file in $run_dir" >&2
      exit 1
    fi
  done
  if [ ! -f "$run_dir/diff.patch" ]; then
    echo "Missing diff.patch in $run_dir" >&2
    exit 1
  fi
}

check_evidence "$RETRY_RUN_DIR"
check_evidence "$SEM_RUN_DIR"

STOP_REASON=$(python3 - <<PY
import json
from pathlib import Path

meta = json.loads(Path("$RETRY_RUN_DIR/meta.json").read_text(encoding="utf-8"))
print(meta.get("stop_reason", ""))
PY
)

if [ "$STOP_REASON" != "COST_LIMIT_REACHED" ] && [ "$STOP_REASON" != "BUDGET_EXHAUSTED" ]; then
  echo "Unexpected stop_reason for retry: $STOP_REASON" >&2
  exit 1
fi

if [ ! -s "$SEM_RUN_DIR/risk_report.md" ]; then
  echo "Missing or empty risk_report.md for SEM scenario" >&2
  exit 1
fi

echo "PASS"
