#!/bin/sh
set -eu

if [ "$#" -ne 1 ]; then
  echo "Usage: $0 /path/to/novel-system-repo" >&2
  exit 2
fi

REPO_PATH="$1"
SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PYTHON_BIN=${PYTHON_BIN:-python3}

"$PYTHON_BIN" "$SCRIPT_DIR/harvest_hellloops.py" "$REPO_PATH"
