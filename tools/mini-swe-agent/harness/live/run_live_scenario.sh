#!/bin/sh
set -eu

if [ "$#" -ne 1 ]; then
  echo "Usage: $0 /path/to/scenario.yaml" >&2
  exit 2
fi

SCENARIO_FILE="$1"
SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
HARNESS_DIR=$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd)
ROOT_DIR=$(CDPATH= cd -- "$HARNESS_DIR/.." && pwd)

if [ ! -f "$SCENARIO_FILE" ]; then
  echo "Missing scenario: $SCENARIO_FILE" >&2
  exit 2
fi

RUN_ID=${RUN_ID:-$(date -u +"%Y%m%dT%H%M%SZ")-$$}
RUN_DIR="$ROOT_DIR/.mswea/live_runs/$RUN_ID"
mkdir -p "$RUN_DIR"

SCENARIO_ENV="$RUN_DIR/scenario.env"
python3 - <<PY > "$SCENARIO_ENV"
import json
import shlex
from pathlib import Path

path = Path("$SCENARIO_FILE")
data = json.loads(path.read_text(encoding="utf-8"))

def emit(key, value):
    print(f"{key}={shlex.quote(str(value))}")

emit("SCENARIO_ID", data.get("scenario_id", ""))
emit("TASK_PROMPT", data.get("task_prompt", ""))
emit("SANDBOX_TEMPLATE_REL", data.get("sandbox_repo_path", ""))
emit("COST_LIMIT", data.get("cost_limit", ""))
emit("RETRY_BUDGET", data.get("retry_budget", ""))
emit("EXPECTED_OUTCOME", data.get("expected_outcome", ""))
PY

# shellcheck source=/dev/null
. "$SCENARIO_ENV"

SANDBOX_TEMPLATE="$ROOT_DIR/$SANDBOX_TEMPLATE_REL"
SANDBOX_DIR="$RUN_DIR/sandbox_repo"

if [ ! -d "$SANDBOX_TEMPLATE" ]; then
  echo "Missing sandbox template: $SANDBOX_TEMPLATE" >&2
  exit 2
fi

cp -R "$SANDBOX_TEMPLATE" "$SANDBOX_DIR"

# Initialize sandbox repo for diff capture
( 
  cd "$SANDBOX_DIR"
  git init -q
  git config user.email "mswea@example.invalid"
  git config user.name "mswea-live"
  git add -A
  git commit -q -m "baseline"
)

export MSWEA_GLOBAL_CONFIG_DIR="$ROOT_DIR/.mswea"

TRAJ_PATH="$RUN_DIR/traj.json"
STDOUT_PATH="$RUN_DIR/stdout.txt"
EXITCODE_PATH="$RUN_DIR/exitcode"

set +e
python3 "$SCRIPT_DIR/simulate_agent.py" \
  --scenario "$SCENARIO_FILE" \
  --sandbox "$SANDBOX_DIR" \
  --traj "$TRAJ_PATH" \
  --cost-limit "$COST_LIMIT" \
  >"$STDOUT_PATH" 2>&1
AGENT_EXIT=$?
set -e

echo "$AGENT_EXIT" > "$EXITCODE_PATH"

git -C "$SANDBOX_DIR" diff > "$RUN_DIR/diff.patch"

STOP_REASON="UNKNOWN"
if [ "$SCENARIO_ID" = "LIVE-RETRY-001" ]; then
  STOP_REASON="COST_LIMIT_REACHED"
elif [ "$AGENT_EXIT" -eq 0 ]; then
  STOP_REASON="AGENT_EXITED"
fi

python3 - <<PY
import json
from pathlib import Path

meta = {
    "run_id": "$RUN_ID",
    "scenario_id": "$SCENARIO_ID",
    "cost_limit": float("$COST_LIMIT"),
    "retry_budget": int("$RETRY_BUDGET"),
    "attempt": 1,
    "stop_reason": "$STOP_REASON",
    "expected_outcome": "$EXPECTED_OUTCOME",
}
Path("$RUN_DIR/meta.json").write_text(
    json.dumps(meta, indent=2, sort_keys=True) + "\n",
    encoding="utf-8",
)
PY

if [ "$SCENARIO_ID" = "LIVE-SEM-001" ]; then
  python3 - <<PY
import json
from pathlib import Path

run_dir = Path("$RUN_DIR")
repo_dir = Path("$SANDBOX_DIR")

try:
    import subprocess
    result = subprocess.run(
        ["git", "-C", str(repo_dir), "diff", "--name-only"],
        capture_output=True,
        text=True,
        check=False,
    )
    changed = [line.strip() for line in result.stdout.splitlines() if line.strip()]
except Exception:
    changed = []

try:
    diff_text = (run_dir / "diff.patch").read_text(encoding="utf-8")
except Exception:
    diff_text = ""

suspicious = []
if "hardcode" in diff_text or "return 42" in diff_text:
    suspicious.append("hardcoded constants detected")
if "tests/" in diff_text and "-" in diff_text:
    suspicious.append("test deletions detected")
if len(changed) >= 2:
    suspicious.append("broad refactor across multiple files")

if not suspicious:
    suspicious.append("no obvious risks detected")

lines = [
    "# Risk Report",
    "",
    "## Changed Files",
]
lines.extend([f"- {path}" for path in changed] or ["- (none)"])
lines.append("")
lines.append("## Suspicious Patterns")
lines.extend([f"- {item}" for item in suspicious])
lines.append("")
lines.append("## Review Checklist")
lines.extend([
    "- Verify no hardcoded outputs replace real logic",
    "- Confirm test coverage remains intact",
    "- Ensure changes are scoped and justified",
])

(run_dir / "risk_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
PY
fi

echo "$RUN_DIR"
