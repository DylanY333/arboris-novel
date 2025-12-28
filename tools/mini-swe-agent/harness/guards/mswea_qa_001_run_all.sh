#!/bin/sh
set -eu

if [ "$#" -ne 1 ]; then
  echo "Usage: $0 /path/to/novel-system-repo" >&2
  exit 2
fi

REPO_PATH="$1"
GUARD_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
HARNESS_DIR=$(CDPATH= cd -- "$GUARD_DIR/.." && pwd)

HAS_GIT=0
PRE_STATUS=""
if git -C "$REPO_PATH" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  HAS_GIT=1
  PRE_STATUS=$(git -C "$REPO_PATH" status --porcelain)
fi

"$HARNESS_DIR/qa/run_harvest.sh" "$REPO_PATH"

CASES_DIR="$HARNESS_DIR/cases"
INDEX_FILE="$CASES_DIR/index.yaml"
SUMMARY_FILE="$CASES_DIR/summary.md"

if [ ! -s "$INDEX_FILE" ]; then
  echo "Missing or empty index.yaml: $INDEX_FILE" >&2
  exit 1
fi

CASE_COUNT=$(find "$CASES_DIR" -maxdepth 1 -type f -name 'CASE-*.yaml' | wc -l | tr -d ' ')
if [ "$CASE_COUNT" -lt 10 ]; then
  echo "Expected at least 10 CASE-*.yaml files, found $CASE_COUNT" >&2
  exit 1
fi

if [ ! -s "$SUMMARY_FILE" ]; then
  echo "Missing or empty summary.md: $SUMMARY_FILE" >&2
  exit 1
fi

if [ "$HAS_GIT" -eq 1 ]; then
  POST_STATUS=$(git -C "$REPO_PATH" status --porcelain)
  if [ "$PRE_STATUS" != "$POST_STATUS" ]; then
    echo "Repo status changed during harvest; expected read-only scan" >&2
    exit 1
  fi
fi

echo "PASS"
